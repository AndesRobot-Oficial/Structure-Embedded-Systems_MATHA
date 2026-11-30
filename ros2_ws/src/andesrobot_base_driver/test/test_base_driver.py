"""Pruebas del puente serie sin el ESP32: protocolo, mensajes y el nodo con un puerto falso.

Correr dentro del contenedor:
    cd /ros2_ws/src/andesrobot_base_driver && python3 -m pytest -q test
"""
import math
import subprocess
import sys

import pytest
import rclpy
from builtin_interfaces.msg import Time
from geometry_msgs.msg import Twist

from andesrobot_base_driver import base_driver
from andesrobot_base_driver.base_driver import format_cmd, imu_msg, odometry_msg, parse_line


def test_linea_de_comando_que_lee_el_firmware():
    assert format_cmd(0.25, -0.1, 0.8) == b'cmd_vel,0.250,-0.100,0.800\n'


def test_odom_sin_giroscopio_queda_como_nan():
    kind, values = parse_line('odom,0.1,-0.2,0.3,nan')
    assert kind == 'odom' and values[:3] == [0.1, -0.2, 0.3] and math.isnan(values[3])


@pytest.mark.parametrize('line, parsed', [
    ('battery,12.34', ('battery', [12.34])),
    ('motor_overcurrent', ('event', 'motor_overcurrent')),
    ('cmd_vel_timeout', ('event', 'cmd_vel_timeout')),
    ('dom,0.1,-0.2,0.3,0.4', None),     # la primera línea a medias después de abrir el puerto
    ('odom,0.1,-0.2', None),            # faltan campos
    ('odom,0.1,x,0.3,0.4', None),
])
def test_parse_line(line, parsed):
    assert parse_line(line) == parsed


def test_odometria_de_ruedas_lleva_velocidades_para_el_ekf():
    msg = odometry_msg(0.2, -0.1, 0.5, Time(sec=3))
    assert (msg.header.frame_id, msg.child_frame_id) == ('odom', 'base_footprint')
    twist = msg.twist.twist
    assert (twist.linear.x, twist.linear.y, twist.angular.z) == (0.2, -0.1, 0.5)
    assert msg.twist.covariance[0] == 0.02 and msg.twist.covariance[35] == 0.05


def test_imu_es_solo_giro_z():
    msg = imu_msg(0.3, Time(sec=3))
    assert msg.header.frame_id == 'imu_link' and msg.angular_velocity.z == 0.3
    assert msg.angular_velocity_covariance[8] == 0.02
    assert msg.orientation_covariance[0] == -1.0 and msg.linear_acceleration_covariance[0] == -1.0


class FakeSerial:
    def __init__(self, *_args, **_kwargs):
        self.rx, self.tx, self.closed = b'', [], False

    def read(self, size):
        data, self.rx = self.rx[:size], self.rx[size:]
        return data

    def write(self, data):
        self.tx.append(data)

    def close(self):
        self.closed = True


class Recorder:
    def __init__(self):
        self.msgs = []

    def publish(self, msg):
        self.msgs.append(msg)


@pytest.fixture
def node(monkeypatch):
    monkeypatch.setattr(base_driver.serial, 'Serial', FakeSerial)
    rclpy.init()
    node = base_driver.BaseDriver()
    node.odom_pub, node.imu_pub = Recorder(), Recorder()
    yield node
    rclpy.try_shutdown()


def test_nombre_del_nodo_y_topicos_del_contrato(node):
    assert node.get_name() == 'base_driver_node'
    assert {name for name, _ in node.get_topic_names_and_types()} >= {
        '/cmd_vel', '/base/wheel_odom', '/base/imu'}
    node.destroy_node()


def test_lineas_partidas_entre_lecturas_se_juntan(node):
    node.serial.rx = b'ery,12.1\nodom,0.1,0.0,0.2,0.05\nodom,0.2,0.0,0.'
    node.read()
    assert len(node.odom_pub.msgs) == 1 and len(node.imu_pub.msgs) == 1
    node.serial.rx = b'3,nan\n'
    node.read()
    assert node.odom_pub.msgs[-1].twist.twist.angular.z == 0.3
    assert len(node.imu_pub.msgs) == 1        # esa línea no trae giroscopio: no hay /base/imu
    node.destroy_node()


def test_cmd_vel_y_reset_llegan_al_puerto(node):
    twist = Twist()
    twist.linear.x, twist.linear.y, twist.angular.z = 0.3, 0.1, -0.5
    node.on_cmd_vel(twist)
    node.on_reset(None, base_driver.Trigger.Response())
    assert node.serial.tx == [b'cmd_vel,0.300,0.100,-0.500\n', b'reset\n']
    node.destroy_node()


def test_al_cerrarse_manda_cero(node):
    port = node.serial
    node.destroy_node()
    assert port.tx[-1] == b'cmd_vel,0.000,0.000,0.000\n' and port.closed


def test_sin_puerto_termina_con_error_y_sin_traceback():
    done = subprocess.run(
        [sys.executable, '-c', 'from andesrobot_base_driver.base_driver import main; main()',
         '--ros-args', '-p', 'port:=/dev/no_existe'],
        capture_output=True, text=True, timeout=20)
    assert done.returncode == 1
    assert 'No se pudo abrir el puerto del ESP32' in done.stderr
    assert 'Traceback' not in done.stderr
