# MARTHA — modelo

**Este paquete vive en el repo de Estructura** (`Structure-Embedded-Systems_MATHA`). El repo de
Navegación tiene una **copia** para su simulación: cuando cambies algo aquí, copia la carpeta
`andesrobot_description` completa a `Navegation/ros2_ws/src/` y en el commit de Navegación di de
qué commit de Estructura viene. No se edita la copia.

Origen: el paquete llegó desde Navegación (commit `dc1ee63`); la geometría de Martha con la torre
(`tower:=true`) se portó del URDF de la tesis (`martha_nav` en `aa16846`).

Convención REP-103/105: +X adelante, +Y izquierda, +Z arriba. Archivos: `urdf/martha.urdf.xacro`
(geometría), `urdf/martha.sim.xacro` (plugins de Gazebo), `config/martha_controllers.yaml`
(ros2_control de las ruedas en Gazebo, con `drive:=mecanum`).

## Frames

| Frame | Dónde |
|---|---|
| `base_footprint` | raíz del árbol, en el suelo bajo el centro del robot |
| `base_link` | en el mismo punto que `base_footprint` (unión directa: las ruedas dejan el chasis a pocos mm del suelo) |
| `laser` | RPLIDAR A2M8, 0.195 m delante de `base_link`, girado 180° (su 0 mira hacia atrás); plano del scan a 0.231 m del suelo |
| `imu_link` | IMU; posición provisoria (centro del chasis, z = 0.1375 m). El contrato dice `imu_link_1`, el nombre de Milo: falta decidir uno |
| `*_wheel` | las 4 ruedas (FL, FR, RL, RR) en x = ±0.21 m, y = ±0.175 m, z = 0.08 m |

## Base

- Ruedas mecanum de radio 0.075 m y ancho 0.045 m, con 12 rodillos a 45° cada una
  (`drive:=mecanum`). `lx + ly` = 0.385 m, igual que en el firmware.
- Caja de contacto 0.58 × 0.41 m (la usan la navegación y el filtro de la torre).

## Martha tal como está construida (`tower:=true`, medida el 2026-10-21)

- Dos tablas de 5 mm: la de abajo con la forma del chasis (tope a 0.095 m) y la de arriba de
  0.57 × 0.405 m (tope a 0.20 m). El LiDAR va sobre la de arriba.
- Torre (rehecha el 2026-12-05, medida con cinta): justo detrás del LiDAR, el elevador de la
  garra, con su cara a 14.3 cm del LiDAR. Una columna central de aluminio de 6 × 6 cm (sube
  1.04 m, 1.75 cm a la derecha del centro) entre dos motores paso a paso de 4.25 cm con su
  soporte de 1.1 cm, 16.7 cm en total, sobre una base de perfiles de 22.5 × 22 × 2 cm; un
  tornillo sin fin por motor y la placa de madera del brazo (23 × 38 × 2 cm) delante. Es lo
  único del robot que ve el LiDAR (Navegación lo borra con su filtro de la torre). Atrás, una
  caja de tablas de 3 mm de 27 × 25.5 × 45 cm cuyos lados empiezan 6 cm sobre la tabla,
  sostenida por dos perfiles de 100 × 20 mm. Con el carro en su tope, la placa empieza 11.5 cm
  sobre la tabla; la base empieza 7 cm detrás del LiDAR. Las masas son estimadas.
- Brazo RX200 (`urdf/rx200.xacro`, el modelo oficial de Interbotix con sus meshes en
  `meshes/rx200/`, frames `rx200/...` como el driver): la base va atornillada de cara a la
  placa de madera, parada y centrada en ella, con la cintura abajo y la cola arriba; sale
  hacia adelante. Con `sim:=true` queda fijo en la pose de observación (nadie lo controla en
  Gazebo); en RViz y en el robot real sus `/joint_states` los publica otro nodo.
- `tower:=false` es el modelo original de la tesis, sin tablas, torre ni brazo y con el LiDAR a 0.2325 m.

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
