"""base_driver_node: /cmd_vel -> ESP32 por serie; odometría de ruedas y giro Z de vuelta a ROS.

Es el puente serie de la tesis (martha_nav/ros/esp32_bridge.py, commit d9a2d19) con los nombres
del contrato. Las protecciones y el techo de velocidad son del firmware (firmware/firmware.ino):
este nodo solo traduce. Protocolo serie (115200 baudios), un mensaje por línea:

    PC -> ESP32   cmd_vel,vx,vy,wz      cada comando; se descarta si no es finito o hay bloqueo; se recorta al techo
    PC -> ESP32   reset                 pedido del operador
    ESP32 -> PC   odom,vx,vy,wz,gz      50 Hz
    ESP32 -> PC   battery,V             1 Hz
    ESP32 -> PC   ready                 al arrancar y tras un reset aceptado
    ESP32 -> PC   motor_overcurrent, battery_too_low    al entrar en bloqueo (una vez)
    ESP32 -> PC   cmd_vel_timeout       500 ms sin cmd_vel: suelta los motores (no frena)
    ESP32 -> PC   wheel_stall_fl, _fr, _rl, _rr   una rueda 1,5 s a tope sin moverse: descansa 1 s
    ESP32 -> PC   reset_blocked         reset rechazado
    ESP32 -> PC   imu_missing           arrancó sin la IMU

Con bloqueo, las líneas cmd_vel se ignoran sin aviso.
"""
import math
import sys
from contextlib import suppress

import rclpy
import serial
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
from rclpy.duration import Duration
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from sensor_msgs.msg import Imu
from std_srvs.srv import Trigger

UNKNOWN = 1e6  # varianza de lo que no se mide
# Las mismas varianzas de la tesis: con ellas se afinó el EKF (config/odom_ekf.yaml).
TWIST_VARIANCE = [0.02, 0.05, UNKNOWN, UNKNOWN, UNKNOWN, 0.05]
GYRO_Z_VARIANCE = 0.02
DATA_FIELDS = {'odom': 4, 'battery': 1}


def format_cmd(vx, vy, wz):
    return f'cmd_vel,{vx:.3f},{vy:.3f},{wz:.3f}\n'.encode()


def parse_line(line):
    """('odom', [vx, vy, wz, gz]), ('battery', [voltios]), ('event', línea) o None.

    None = línea dañada, típicamente la primera a medias después de abrir el puerto.
    """
    kind, _, rest = line.partition(',')
    if kind not in DATA_FIELDS:
        return ('event', line) if line.isidentifier() else None
    try:
        values = [float(v) for v in rest.split(',')]
    except ValueError:
        return None
    return (kind, values) if len(values) == DATA_FIELDS[kind] else None


def odometry_msg(vx, vy, wz, stamp):
    """Solo velocidades: la pose la integra el EKF."""
    msg = Odometry()
    msg.header.stamp, msg.header.frame_id, msg.child_frame_id = stamp, 'odom', 'base_footprint'
    msg.twist.twist.linear.x, msg.twist.twist.linear.y, msg.twist.twist.angular.z = vx, vy, wz
    msg.twist.covariance = [0.0] * 36
    for i, variance in enumerate(TWIST_VARIANCE):
        msg.twist.covariance[i * 7] = variance
    return msg


def imu_msg(gz, stamp):
    """Solo el giro Z; covariance[0] = -1 marca que no hay orientación ni aceleración."""
    msg = Imu()
    msg.header.stamp, msg.header.frame_id = stamp, 'imu_link'
    msg.angular_velocity.z = gz
    msg.angular_velocity_covariance = [UNKNOWN, 0.0, 0.0, 0.0, UNKNOWN, 0.0, 0.0, 0.0, GYRO_Z_VARIANCE]
    msg.orientation_covariance[0] = -1.0
    msg.linear_acceleration_covariance[0] = -1.0
    return msg


class BaseDriver(Node):
    def __init__(self):
        super().__init__('base_driver_node')
        port = self.declare_parameter('port', '/dev/martha_esp32').value
        try:
            self.serial = serial.Serial(port, 115200, timeout=0)
        except serial.SerialException as error:
            self.get_logger().fatal(
                f'No se pudo abrir el puerto del ESP32 ({error}). ¿Está conectado? Sin las reglas '
                f'udev (docker/udev) dale el puerto a mano: port:=/dev/ttyUSB0')
            raise
        self.buffer = b''
        self.last_odom = self.get_clock().now()
        self.odom_pub = self.create_publisher(Odometry, '/base/wheel_odom', 10)
        self.imu_pub = self.create_publisher(Imu, '/base/imu', 10)
        self.create_subscription(Twist, '/cmd_vel', self.on_cmd_vel, 10)
        self.create_service(Trigger, '~/reset', self.on_reset)
        self.create_timer(0.01, self.read)

    def on_cmd_vel(self, msg):
        self.serial.write(format_cmd(msg.linear.x, msg.linear.y, msg.angular.z))

    def on_reset(self, _request, response):
        self.serial.write(b'reset\n')
        response.success = True
        response.message = 'reset enviado; la respuesta (ready / reset_blocked) sale en el log'
        return response

    def read(self):
        *lines, self.buffer = (self.buffer + self.serial.read(4096)).split(b'\n')
        now = self.get_clock().now()
        for raw in lines:
            parsed = parse_line(raw.decode(errors='replace').strip())
            if parsed is None:
                continue
            kind, values = parsed
            if kind == 'odom':
                self.last_odom = now
                stamp = now.to_msg()
                self.odom_pub.publish(odometry_msg(*values[:3], stamp))
                if math.isfinite(values[3]):
                    self.imu_pub.publish(imu_msg(values[3], stamp))
            elif kind == 'battery':
                self.get_logger().info(f'batería {values[0]:.2f} V', throttle_duration_sec=30.0)
            else:
                self.get_logger().warning(f'ESP32: {values}')
        if now - self.last_odom > Duration(seconds=1.0):
            self.get_logger().warning('1 s sin odometría del ESP32', throttle_duration_sec=5.0)

    def destroy_node(self):
        with suppress(serial.SerialException):   # puede ser el puerto lo que falló (desconectado)
            self.serial.write(format_cmd(0.0, 0.0, 0.0))
        self.serial.close()
        super().destroy_node()


def main():
    rclpy.init()
    try:
        node = BaseDriver()
    except serial.SerialException:
        rclpy.try_shutdown()
        sys.exit(1)             # ya se explicó en el log, sin traceback
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass                    # Ctrl+C
    except Exception:
        if rclpy.ok():          # si no, Ctrl+C apagó ROS debajo del executor (un RCLError)
            raise
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
