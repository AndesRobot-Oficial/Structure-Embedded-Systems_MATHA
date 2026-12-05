# MARTHA — modelo

**Este paquete vive en el repo de Estructura** (`Structure-Embedded-Systems_MATHA`). El repo de
Navegación tiene una **copia** para su simulación: cuando cambies algo aquí, copia la carpeta
`andesrobot_description` completa a `Navegation/ros2_ws/src/` y en el commit de Navegación di de
qué commit de Estructura viene. No se edita la copia.

Convención REP-103/105: +X adelante, +Y izquierda, +Z arriba. Archivos: `urdf/martha.urdf.xacro`
(geometría), `urdf/martha.sim.xacro` (plugins de Gazebo), `config/martha_controllers.yaml`
(ros2_control de las ruedas en Gazebo, con `drive:=mecanum`).

## Frames

| Frame | Dónde |
|---|---|
| `base_footprint` | raíz del árbol, en el suelo bajo el centro del robot |
| `base_link` | en el mismo punto que `base_footprint` (unión directa: las ruedas dejan el chasis a pocos mm del suelo) |
| `laser` | RPLIDAR A2M8, 0.195 m delante de `base_link` y **girado 180°** (yaw = π); plano del scan a 0.231 m del suelo. El driver no debe voltear el scan (`flip_x_axis: false`): el giro ya va en la TF |
| `imu_link` | IMU; posición provisoria (centro del chasis, z = 0.1375 m). El contrato dice `imu_link_1`, el nombre de Milo: falta decidir uno |
| `*_wheel` | las 4 ruedas (FL, FR, RL, RR) en x = ±0.21 m, y = ±0.175 m, z = 0.08 m |

## Base

- Ruedas mecanum de radio 0.075 m y ancho 0.045 m, con 15 rodillos a 45° cada una
  (`drive:=mecanum`). `lx + ly` = 0.385 m, igual que en el firmware.
- Caja de contacto 0.58 × 0.41 m (la usan la navegación y el filtro de la torre).

## Martha tal como está construida (`tower:=true`, medida el 2026-10-21, el 2026-11-24 y el 2026-12-05)

Geometría de la tesis (`martha_nav`, commit `d9a2d19`, la versión del jurado), con los frames del
contrato y el marco y las masas de Estructura. La torre se rehízo el 2026-12-05.

- Dos tablas de 5 mm: la de abajo con la forma del chasis (tope a 0.095 m) y la de arriba de
  0.57 × 0.405 m (tope a 0.20 m). El LiDAR va sobre la de arriba, 0.195 m delante de `base_link`
  y montado al revés (girado 180°), medido de nuevo el 2026-11-24 tras montar el elevador.
- Marco entre las tablas, de perfil de 20 × 20 mm en y = ±0.11 m (bajo la torre anterior): por
  lado, un largo sobre la tabla de abajo y otro bajo la de arriba, unidos por dos verticales en
  x = ±0.125 m. Adelante y atrás lo cierra un perfil doble de 20 × 40 mm sobre la tabla de abajo.
  Queda bajo el plano del LiDAR. Posiciones sacadas de fotos, sin medir con cinta.
- Torre (rehecha el 2026-12-05, medida con cinta): justo detrás del LiDAR, el elevador de la
  garra, con su cara a 14.3 cm del LiDAR. Una columna central de aluminio de 6 × 6 cm (sube
  1.04 m, 1.75 cm a la derecha del centro) entre dos motores paso a paso de 4.25 cm con su
  soporte de 1.1 cm, 16.7 cm en total, sobre una base de perfiles de 22.5 × 22 × 2 cm; un
  tornillo sin fin por motor y la placa de madera del brazo (23 × 38 × 2 cm) delante. Es lo
  único del robot que ve el LiDAR (Navegación lo borra con su filtro de la torre). Atrás, una
  caja de tablas de 3 mm de 27 × 25.5 × 45 cm cuyos lados empiezan 6 cm sobre la tabla,
  sostenida por dos perfiles de 100 × 20 mm. Con el carro en su tope, la placa empieza 11.5 cm
  sobre la tabla; la base empieza 7 cm detrás del LiDAR. Las masas de la torre son estimadas.
- Masa: 11.87 kg pesados el 2026-11-04 con la torre anterior de 4 postes (cada rueda 0.613 kg,
  batería 0.423 kg). Con la torre nueva no se ha vuelto a pesar: el modelo da 12.47 kg, con la
  torre estimada. `base_link` lleva lo que no tiene link propio (5.448 kg), con su centro de masa
  puesto para que el robot de entonces quedara en x = −0.10 m, y = 0, según el peso bajo cada
  rueda. La altura del centro de masa es estimada. `test_masa_y_centro_de_masa_medidos` vigila
  Martha sin la torre (9.49 kg, x = −0.095 m) y `test_laser_como_esta_montado` la posición y el
  giro del LiDAR.
- `tower:=false` es el modelo original de la tesis, sin tablas ni torre y con el LiDAR a 0.2325 m.

## Argumentos del xacro

| Arg | Default | Uso |
|---|---|---|
| `drive` | `planar` | `planar`: ruedas fijas y Gazebo mueve el cuerpo con `/cmd_vel`. `mecanum`: ruedas con rodillos y ros2_control |
| `tower` | `true` | la torre y las dos tablas (Martha real) |
| `sim` | `false` | `true` agrega los plugins de Gazebo (`martha.sim.xacro`) |
| `lidar_samples` | `360` | rayos por vuelta del LiDAR simulado |
| `controllers_file` | `config/martha_controllers.yaml` | controladores de ros2_control con `drive:=mecanum` |

**Nunca escribas dos puntos seguidos de un espacio** en los `.xacro`, ni en comentarios: con
`drive:=mecanum`, `gazebo_ros2_control` lee el URDF como YAML y falla sin avisar.
`test/test_urdf.py` lo revisa.
