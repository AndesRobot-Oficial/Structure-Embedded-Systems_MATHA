# andesrobot_base_driver

La parte del PC de la base de Martha: recibe `/cmd_vel`, se lo pasa al ESP32 por el puerto serie y
devuelve la odometría con los nombres del contrato. El firmware del ESP32 está en
[`firmware/`](../../../firmware/README.md); este paquete no lo reemplaza, habla con él.

Es el puente serie de la tesis (`martha_nav`, commit `d9a2d19`, la versión del jurado), el mismo
que se probó en el piso con este firmware, con los nombres cambiados. Por eso se eligió en vez de
micro-ROS.

```text
/cmd_vel ──> base_driver_node ──serie──> ESP32 (PI de las 4 ruedas)
             base_driver_node <──serie── ESP32 (velocidad del cuerpo + giro Z, 50 Hz)
             base_driver_node ──/base/wheel_odom──> odom_ekf_node ──> /base/odom + TF odom → base_footprint
             base_driver_node ──/base/imu─────────^
```

## Nodos, tópicos y frames

| Nodo | Entra | Sale |
|---|---|---|
| `base_driver_node` | `/cmd_vel` (`geometry_msgs/Twist`: `linear.x`, `linear.y`, `angular.z`) | `/base/wheel_odom` (`nav_msgs/Odometry`, `odom` → `base_footprint`, solo velocidades), `/base/imu` (`sensor_msgs/Imu`, frame `imu_link`, solo giro Z) |
| `odom_ekf_node` (`robot_localization`) | `/base/wheel_odom`, `/base/imu` | `/base/odom` (`nav_msgs/Odometry`) y la TF `odom → base_footprint` |

- Parámetro `port` de `base_driver_node`: por defecto `/dev/martha_esp32`, el nombre fijo de las
  reglas udev ([`docker/udev`](../../../docker/udev/README.md)).
- Servicio `/base_driver_node/reset` (`std_srvs/Trigger`): manda `reset` al ESP32 para salir de un
  bloqueo. La respuesta del firmware (`ready` o `reset_blocked`) sale en el log.
- Al cerrarse (Ctrl+C) manda `cmd_vel,0,0,0`.
- El EKF usa las covarianzas y el yaml de la tesis ([`config/odom_ekf.yaml`](config/odom_ekf.yaml));
  solo cambiaron los nombres. La IMU viene en `imu_link`, así que el EKF necesita la TF
  `base_footprint → imu_link` del URDF. Sin ella **deja la IMU afuera sin avisar** y fusiona solo
  las ruedas (se comprobó con un ESP32 falso). Por eso el launch arranca también
  `robot_state_publisher` con el URDF (`andesrobot_description`, Martha con torre); si otro launch
  ya lo corre: `modelo:=false`.

## Lanzarlo

En el laptop de Martha, desde la raíz del repo de Estructura:

```bash
./robot.sh base
```

O dentro de un contenedor con acceso a los USB:

```bash
ros2 launch andesrobot_base_driver base_driver.launch.py
```

Sin las reglas udev: `port:=/dev/ttyUSB0`. Si el puerto no abre, `base_driver_node` lo dice y
termina, y con él el launch entero (el EKF solo no sirve).

Prueba rápida sin Navegación (en otra terminal, dentro del contenedor: `./robot.sh shell`): `ros2 topic hz /base/odom` (~50 Hz) y

```bash
ros2 topic pub -r 20 /cmd_vel geometry_msgs/msg/Twist "{linear: {x: 0.2}}"
```

## Si deja de llegar `/cmd_vel`

A los **500 ms** sin `cmd_vel` el firmware deja de controlar las ruedas y avisa `cmd_vel_timeout`
(sale en el log de `base_driver_node`). **No frena, a propósito:** los motores quedan sueltos y
Martha rueda por inercia. En la tesis, tras un cero a 0,35 m/s rodó ~17 cm. Si el corte es porque
`/cmd_vel` dejó de llegar, antes Martha sigue 500 ms al último comando. Quien necesite una parada
corta tiene que frenar en otro lado. Detalle en el
[README del firmware](../../../firmware/README.md#qué-pasa-si-deja-de-llegar-cmd_vel).

## Protocolo serie

115200 baudios, una línea por mensaje terminada en `\n`. Velocidades en m/s y rad/s.

| Dirección | Línea | Significado |
|---|---|---|
| PC → ESP32 | `cmd_vel,vx,vy,wz` | Orden de velocidad |
| PC → ESP32 | `reset` | Pedido de rearme |
| ESP32 → PC | `odom,vx,vy,wz,gz` | Velocidad del cuerpo (ruedas) y giro Z de la IMU, 50 Hz (`nan` si no hay IMU) |
| ESP32 → PC | `battery,V` | Batería, 1 Hz (hoy apagado: `BATTERY_SENSE = false` en el firmware) |
| ESP32 → PC | `ready` | Arranque o rearme aceptado |
| ESP32 → PC | `reset_blocked` | Rearme rechazado |
| ESP32 → PC | `motor_overcurrent`, `battery_too_low` | Bloqueo: duerme los drivers hasta un `reset` aceptado |
| ESP32 → PC | `cmd_vel_timeout` | 500 ms sin `cmd_vel`: deja de controlar y suelta los motores |
| ESP32 → PC | `wheel_stall_fl`, `_fr`, `_rl`, `_rr` | Esa rueda lleva 1,5 s a PWM 255 sin moverse: queda suelta 1 s y reintenta |
| ESP32 → PC | `imu_missing` | Arrancó sin IMU |

`cmd_vel` se ignora sin aviso mientras hay bloqueo o si trae valores no finitos, y se recorta a
1,0 m/s por eje y 2,0 rad/s. Por debajo de 0,01 m/s y 0,02 rad/s es una parada. Los eventos
(`ready`, `cmd_vel_timeout`...) salen como avisos en el log; la batería, cada 30 s.

## Pruebas

Sin el ESP32 (protocolo, mensajes, el nodo con un puerto falso y la salida sin puerto):

```bash
cd /ros2_ws/src/andesrobot_base_driver && python3 -m pytest -q test
```

## Cómo lo usa Navegación

El repo de Navegación lo descarga con versión fija, como el driver del LiDAR: `docker/martha.repos`
clona este repo en un tag (`base-v1`, ...) y el Dockerfile compila solo este paquete en
`/opt/martha_drivers`. Para publicar un cambio: unirlo a `main`, crear un tag nuevo y cambiar el
`version:` de `martha.repos` en los dos repos.
