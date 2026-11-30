[← Inicio](../../README.md)

# Integración con ROS 2

```text
/cmd_vel → puente serial → ESP32 → control de ruedas
ESP32 → velocidades de ruedas y giro Z → puente → /wheel/odometry + /imu
/wheel/odometry + /imu → EKF → /odom
RPLIDAR → /scan
```

## Archivos

- [esp32_bridge.py](referencia/esp32_bridge.py): copia del nodo de traducción serial.
- [common.py](referencia/common.py): utilidad compartida importada por el nodo original.
- [ekf.yaml](config/ekf.yaml): fusión de vx, vy y velocidad angular odométrica con giro Z de IMU.
- [rplidar.yaml](config/rplidar.yaml): configuración de RPLIDAR A2M8.

Son copias de referencia del paquete `martha_nav` (commit `d9a2d19`, la versión del jurado), no un paquete ROS instalable independiente, y usan los nombres de la tesis (`lidar`, `/scan`), no los del contrato. `rplidar.yaml` deja `flip_x_axis: false` porque el giro de 180° del LiDAR ya está en el URDF: voltearlo también en el driver lo giraría dos veces. El puente conserva la importación `martha_nav.ros.common`; para ejecutarlo se necesita el paquete de origen y sus dependencias (`rclpy`, mensajes ROS, `std_srvs`, `pyserial`). EKF y LiDAR requieren `robot_localization` y `rplidar_ros`.

## Protocolo de esta copia

Serial a 115200 baudios, líneas terminadas en salto de línea. Velocidades lineales en m/s y angulares en rad/s.

| Dirección | Línea | Significado |
|---|---|---|
| PC → ESP32 | `cmd_vel,vx,vy,wz` | Orden de velocidad |
| PC → ESP32 | `reset` | Solicitud de rearme |
| ESP32 → PC | `odom,vx,vy,wz,gz` | Velocidad del cuerpo y giro de IMU |
| ESP32 → PC | `battery,V` | Medición de batería |
| ESP32 → PC | `ready` | Arranque o rearme aceptado |
| ESP32 → PC | `reset_blocked` | Rearme rechazado |
| ESP32 → PC | `motor_overcurrent`, `battery_too_low` | Bloqueo: duerme los drivers hasta un `reset` aceptado |
| ESP32 → PC | `cmd_vel_timeout` | 500 ms sin `cmd_vel`: deja de controlar y suelta los motores (sin freno) |
| ESP32 → PC | `wheel_stall_fl`, `_fr`, `_rl`, `_rr` | Esa rueda lleva 1,5 s a PWM 255 sin moverse: queda suelta 1 s y reintenta |
| ESP32 → PC | `imu_missing` | Arranque sin IMU |

`cmd_vel` se ignora sin aviso mientras hay bloqueo, si trae valores no finitos, y se recorta a
1,0 m/s por eje y 2,0 rad/s. Por debajo de 0,01 m/s y 0,02 rad/s es una parada.

**Ni el cero ni el timeout frenan.** Con `cmd_vel,0,0,0` o a los 500 ms sin comando las ruedas
quedan sueltas y Martha rueda por inercia: ~17 cm tras el cero a 0,35 m/s (medido en la tesis el
2026-11-25; frenando eran ~7 cm, pero el freno se quitó el 2026-11-27). Más detalle en el
[README del firmware](../../firmware/README.md#qué-pasa-si-deja-de-llegar-cmd_vel).

El EKF integra la pose en el PC; la ESP32 reporta velocidades. El mensaje de IMU contiene giro Z, no orientación completa. El servicio de reset del puente informa del envío; el resultado del firmware llega por serial.

[Repositorio completo de navegación](https://github.com/Mocolax/martha_nav). Consultar allí la revisión que corresponda al robot antes de combinar software de distintas fechas.
