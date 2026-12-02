<p align="center">
  <img src="docs/imagenes/portada.svg" alt="MARTHA — Estructura y sistemas embebidos. Del circuito al movimiento." width="100%">
</p>

<p align="center">
  <a href="docs/hardware/electrica/README.md"><strong>Eléctrica</strong></a> ·
  <a href="firmware/README.md"><strong>Firmware</strong></a> ·
  <a href="ros2_ws/src/andesrobot_description/docs/ROBOT.md"><strong>Modelo (URDF)</strong></a> ·
  <a href="docs/hardware/bom/README.md"><strong>Materiales</strong></a> ·
  <a href="docs/evidencias/README.md"><strong>Ver el robot</strong></a>
</p>

<div align="center">

![ROS 2 Humble](https://img.shields.io/badge/ROS_2-Humble-22314E?logo=ros&logoColor=white)
![ESP32](https://img.shields.io/badge/ESP32-Arduino_3.x-E7352C?logo=espressif&logoColor=white)
![Ubuntu 22.04](https://img.shields.io/badge/Ubuntu-22.04_(Docker)-E95420?logo=ubuntu&logoColor=white)

Equipo de **Estructura y Electrónica** de AndesRobot · Colombia

</div>

# Una base móvil, cuatro ruedas, un sistema integrado

**MARTHA** combina una base mecanum, control de motores con ESP32 y sensores conectados a ROS 2.
Aquí está todo lo de Estructura: la electrónica, el firmware del ESP32, el modelo del robot (URDF)
y los paquetes ROS de la base. Sigue el mismo orden que
[`milo_ws`](https://github.com/alejapinzonf/milo_ws) (el workspace de Milo) y la
[arquitectura ROS 2 de AndesRobot](https://alejapinzonf.github.io/Robot_arquitecture_ROS2/):
Estructura es dueña de los motores, los encoders, la IMU, la odometría (`/base/odom`), los botones,
las luces y `robot_state_publisher`. La navegación está en el repo
[Navegation](https://github.com/AndesRobot-Oficial/Navegation).

<table>
<tr>
<td width="50%"><a href="docs/evidencias/README.md"><img src="docs/evidencias/fotos/14_video5_00m25s_martha_fisico.png" alt="Estructura de aluminio y computador a bordo de MARTHA" width="100%"></a></td>
<td width="50%"><a href="docs/evidencias/README.md"><img src="docs/evidencias/fotos/03_video2_01m58s_rviz_mapa_ruta_goal.png" alt="Mapa y ruta de navegación de MARTHA en RViz" width="100%"></a></td>
</tr>
<tr><td align="center"><strong>La plataforma física</strong><br>Estructura, electrónica y cómputo a bordo.</td><td align="center"><strong>El sistema en operación</strong><br>Mapa y seguimiento de ruta en RViz.</td></tr>
</table>

## La plataforma en cifras

| Tracción y control | Sensores y alimentación |
|---|---|
| **4 ruedas mecanum** · diámetro de 150 mm | **RPLIDAR A2M8** · medición del entorno (lo configura Navegación) |
| **4 Pololu 4753** · motor nominal de 12 V, reducción 50:1 | **MPU6050** · velocidad angular |
| **4 Pololu 5285** · drivers MPQ6612A | **Batería documentada como 15 V** · capacidad por confirmar |
| **ESP32 DevKit/WROOM** · control de la base | **PC a bordo** · USB para ESP32 y LiDAR, ROS 2 Humble |

## Del comando al movimiento

```mermaid
flowchart LR
    PC["PC · ROS 2"] -->|"Comando serial"| ESP["ESP32 · Control PI"]
    ESP -->|"PWM"| DRV["4 drivers · Pololu 5285"]
    DRV --> MOT["4 motores · Ruedas mecanum"]
    MOT -->|"Encoders"| ESP
    IMU["MPU6050"] --> ESP
    ESP -->|"Velocidades + giro Z"| PC
    LIDAR["RPLIDAR A2M8"] -->|"USB"| PC
```

El ESP32 controla las ruedas y reporta velocidades. El PC fusiona la odometría con la IMU (EKF)
y recibe las mediciones del LiDAR. El PC y el ESP32 hablan por un protocolo serie propio, y en el PC lo traduce a ROS 2 el paquete
[andesrobot_base_driver](ros2_ws/src/andesrobot_base_driver/README.md) (el puente serie de la tesis;
se descartó micro-ROS).

---

## Contenido

1. [Instalar (una vez por computador)](#1-instalar-una-vez-por-computador)
2. [El modelo de Martha](#2-el-modelo-de-martha)
3. [Martha física](#3-martha-física)
4. [Todos los comandos](#4-todos-los-comandos)
5. [Qué hay en el repo](#5-qué-hay-en-el-repo)
6. [El contrato: lo que publica Estructura](#6-el-contrato-lo-que-publica-estructura)
7. [Estado y lo que falta](#7-estado-y-lo-que-falta)

> Lo de ROS corre dentro de **Docker** (Ubuntu 22.04 + ROS 2 Humble), así que funciona igual en
> cualquier Ubuntu. Tu código vive en tu PC (`ros2_ws/`) y el contenedor lo ve como `/ros2_ws`:
> editas en tu PC y compilas/corres dentro de Docker con `./sim.sh` o `./robot.sh`.

---

## 1. Instalar (una vez por computador)

### Docker

```bash
sudo apt update
sudo apt install -y docker.io docker-compose-v2 docker-buildx git curl x11-xserver-utils
sudo usermod -aG docker,dialout $USER
```

Después **reinicia** el computador (o cierra sesión y vuelve a entrar). `dialout` es el grupo que
puede usar los puertos USB-serie: hace falta para cargar el firmware desde el PC. Para ver si quedó bien:

```bash
docker run --rm hello-world
```

Tiene que decir `Hello from Docker!`. Si dice *permission denied*, falta reiniciar.

<details>
<summary><b>Solo si tu computador tiene tarjeta NVIDIA</b> (clic para ver)</summary>

```bash
curl -fsSL https://nvidia.github.io/libnvidia-container/gpgkey | sudo gpg --dearmor -o /usr/share/keyrings/nvidia-container-toolkit-keyring.gpg
curl -s -L https://nvidia.github.io/libnvidia-container/stable/deb/nvidia-container-toolkit.list | sed 's#deb https://#deb [signed-by=/usr/share/keyrings/nvidia-container-toolkit-keyring.gpg] https://#g' | sudo tee /etc/apt/sources.list.d/nvidia-container-toolkit.list
sudo apt update
sudo apt install -y nvidia-container-toolkit
sudo nvidia-ctk runtime configure --runtime=docker
sudo systemctl restart docker
```

Sin esto igual funciona, pero RViz dibuja con la CPU.
</details>

### El repo

Los dos repos de Martha van uno al lado del otro, en la misma carpeta:

```bash
mkdir -p ~/AndesRobot && cd ~/AndesRobot
git clone https://github.com/AndesRobot-Oficial/Structure-Embedded-Systems_MATHA.git
git clone https://github.com/AndesRobot-Oficial/Navegation.git
```

> La **primera vez** que corras `./sim.sh` se demora harto (15-30 min): construye la imagen de
> Docker `martha:humble` y compila. Es la misma imagen del repo de Navegación: si ya la
> construiste allá, aquí parte en segundos.

### Para el firmware (Arduino)

```bash
curl -fsSL https://raw.githubusercontent.com/arduino/arduino-cli/master/install.sh | BINDIR=~/.local/bin sh
```

```bash
arduino-cli core update-index --additional-urls https://espressif.github.io/arduino-esp32/package_esp32_index.json && arduino-cli core install esp32:esp32 --additional-urls https://espressif.github.io/arduino-esp32/package_esp32_index.json
```

`arduino-cli` queda en `~/.local/bin`. Ubuntu lo agrega al `PATH` al iniciar sesión si la carpeta ya
existe; si `arduino-cli` dice *command not found*, cierra sesión y vuelve a entrar. Detalles en
[firmware](firmware/README.md).

---

## 2. El modelo de Martha

```bash
cd ~/AndesRobot/Structure-Embedded-Systems_MATHA
./sim.sh
```

Abre RViz con el URDF de Martha tal como está construida: chasis, ruedas, LiDAR, IMU y la torre de
aluminio. `./sim.sh mecanum` muestra las ruedas con sus rodillos. Medidas, frames y argumentos en
[ROBOT.md](ros2_ws/src/andesrobot_description/docs/ROBOT.md).

> **El URDF vive aquí y Navegación tiene una copia** para su simulación en Gazebo. Si lo cambias,
> copia la carpeta `ros2_ws/src/andesrobot_description` completa a
> `../Navegation/ros2_ws/src/` y haz el commit allá diciendo de qué commit de este repo viene.

Las pruebas del URDF (que se pueda expandir y que no tenga "dos puntos + espacio", que rompe
ros2_control) corren con `./sim.sh pruebas`.

---

## 3. Martha física

### Puertos fijos para el ESP32 y el LiDAR (una vez, en el laptop de Martha)

El ESP32 y el RPLIDAR usan el mismo chip USB-serie y Linux los numera en cualquier orden. Las
reglas de [docker/udev](docker/udev/README.md) les dan nombres fijos: **`/dev/martha_esp32`** y
**`/dev/martha_lidar`**. Para ver los números de serie: `./robot.sh puertos`.

### Cargar el firmware

Con el ESP32 conectado al PC (en el laptop de Martha o en el tuyo):

```bash
arduino-cli compile --fqbn esp32:esp32:esp32doit-devkit-v1 firmware
```

```bash
arduino-cli upload --fqbn esp32:esp32:esp32doit-devkit-v1 -p /dev/martha_esp32 firmware
```

Sin las reglas udev, el puerto es el `/dev/ttyUSB*` del ESP32 (`./robot.sh puertos`): `-p /dev/ttyUSB0`.

### Probar la base sin ROS

```bash
./robot.sh serial
```

Es una terminal con el ESP32: al arrancar responde `ready`; escribe `cmd_vel,0.1,0,0` y las ruedas
avanzan (si no llega otro comando en 500 ms, el firmware las suelta y Martha rueda hasta pararse: no
frena); el ESP32 responde `odom,vx,vy,wz,gz`
50 veces por segundo. Salir: `Ctrl+]`. Hazlo **con las ruedas en el aire** y sigue la
[puesta en marcha](docs/puesta_en_marcha.md).

> **Sin protecciones todavía:** el divisor de batería y el comparador de sobrecorriente no están
> soldados, así que el firmware no detiene el robot con batería baja ni con un motor trabado.

### La base en ROS

```bash
./robot.sh base
```

Arranca [andesrobot_base_driver](ros2_ws/src/andesrobot_base_driver/README.md): `base_driver_node`
pasa `/cmd_vel` al ESP32 y publica `/base/wheel_odom` y `/base/imu`, y `odom_ekf_node` (el EKF de
la tesis) publica `/base/odom` y la TF `odom → base_footprint`; también arranca
`robot_state_publisher` con el URDF (el EKF lo necesita para usar la IMU). Queda en primer plano:
`Ctrl+C` lo detiene y manda un cero al ESP32. Navegación usa el mismo paquete, descargado con versión fija.
Sin las reglas udev: `ESP32=/dev/ttyUSB0 ./robot.sh base`.

Para comprobarla, en otra terminal (los comandos `ros2` van dentro del contenedor):

```bash
./robot.sh shell
```
```bash
ros2 topic hz /base/odom
```

Tienen que llegar unos 50 mensajes por segundo. Con eso corriendo, Navegación ya puede mapear y
navegar (`./robot.sh mapear` / `./robot.sh nav <mapa>` en su repo).

### Antes de la prueba: alistar el laptop de Martha

Hazlo el día antes, con internet. Lo de Navegación (LiDAR, mapa, lugares) está en su README.

1. **Docker**, y tu usuario en los grupos `docker` y `dialout` ([Instalar](#1-instalar-una-vez-por-computador)).
2. **Los dos repos**, uno al lado del otro en `~/AndesRobot` ([El repo](#el-repo)). Si ya estaban,
   al día:
   ```bash
   cd ~/AndesRobot/Structure-Embedded-Systems_MATHA && git checkout main && git pull
   ```
   ```bash
   cd ~/AndesRobot/Navegation && git checkout main && git pull
   ```
3. **Construir la imagen ya**, no frente al equipo: la primera vez descarga y compila todo (15-30
   min). Es la misma imagen `martha:humble` de Navegación, así que basta una vez en cualquiera de
   los dos repos:
   ```bash
   cd ~/AndesRobot/Structure-Embedded-Systems_MATHA && ./robot.sh
   ```
4. **El firmware del ESP32.** El de `firmware/` es el que se presentó al jurado (30 nov). Si el
   ESP32 ya lo tiene, no hay que cargar nada; si no sabes cuál tiene, cárgalo
   ([Cargar el firmware](#cargar-el-firmware)).
5. **El puerto del ESP32**: `/dev/martha_esp32` con las [reglas udev](docker/udev/README.md); sin
   ellas, el `/dev/ttyUSB*` que muestre `./robot.sh puertos`.
6. **Probar la base** con las ruedas en el aire: `./robot.sh base` y `ros2 topic hz /base/odom`
   (arriba). Con el teleop de Navegación (`./robot.sh teleop` allá) las ruedas tienen que girar.

---

## 4. Todos los comandos

Todos desde la carpeta del repo.

| Comando | Qué hace |
|---|---|
| `./sim.sh` | el modelo de Martha en RViz |
| `./sim.sh mecanum` | igual, con las ruedas mecanum y sus rodillos |
| `./sim.sh pruebas` | pruebas (pytest) de los paquetes ROS |
| `./sim.sh shell` / `build` / `stop` | terminal en el contenedor / recompilar / apagar |
| `./sim.sh cpu` / `software` / `gpu` | sin NVIDIA / RViz negro / con qué tarjeta dibuja |
| `./robot.sh` | (laptop de Martha) contenedor con acceso a los USB |
| `./robot.sh base` | la base en ROS: `/cmd_vel` → ESP32, `/base/odom` y la TF (`ESP32=/dev/ttyUSB0` sin udev) |
| `./robot.sh puertos` | los puertos USB conectados, para las reglas udev |
| `./robot.sh serial` | terminal serial con el ESP32 (`ESP32=/dev/ttyUSB0` sin udev) |
| `./robot.sh shell` / `build` / `stop` | igual que en `sim.sh`, en modo robot |

---

## 5. Qué hay en el repo

```text
Structure-Embedded-Systems_MATHA/
├── sim.sh                     el modelo y las pruebas, en tu PC
├── robot.sh                   en el laptop de Martha (USB del ESP32 y del LiDAR)
├── docker/                    la imagen martha:humble (copia exacta de la de Navegación, salvo
│   │                          compose.yaml); martha.repos baja los drivers del LiDAR y de la base
│   └── udev/                  nombres fijos /dev/martha_esp32 y /dev/martha_lidar
├── firmware/                  sketch del ESP32 (control PI, encoders, IMU, protocolo serial) y
│                              sketches de prueba para la puesta en marcha
├── docs/
│   ├── hardware/              todo lo físico
│   │   ├── electrica/         diagramas, pines y conexiones, presupuesto de potencia, revisión
│   │   ├── bom/               materiales y compras
│   │   ├── cad/               geometría y estado del diseño mecánico
│   │   └── pcb/               proyecto KiCad de la placa (esquemático, PCB, Gerbers) y su BOM
│   ├── integracion_ros2/      dónde quedó la integración de la tesis y el yaml del LiDAR
│   ├── evidencias/            fotos y videos del robot funcionando
│   ├── fuentes_tesis/         fragmentos LaTeX de la tesis
│   ├── puesta_en_marcha.md    comprobaciones antes de operar
│   └── estado_y_pendientes.md lo que falta y las diferencias entre fuentes
└── ros2_ws/src/
    ├── andesrobot_description   URDF de Martha (Navegación tiene una copia)
    └── andesrobot_base_driver   driver de la base: puente serie con el ESP32 + EKF (Navegación lo
                                 descarga por tag)
```

---

## 6. El contrato: lo que publica Estructura

Navegación y Estructura se conectan solo por estos tópicos. Navegación nunca toca un motor.

| Interfaz | Tipo | Quién | Hoy |
|---|---|---|---|
| `/cmd_vel` | `geometry_msgs/Twist` (`linear.x`, `linear.y`, `angular.z`) | Navegación → Estructura | `base_driver_node` lo pasa al ESP32 |
| `/base/odom` + TF `odom → base_footprint` | `nav_msgs/Odometry` | Estructura | `odom_ekf_node`: EKF de ruedas (`/base/wheel_odom`) + IMU |
| `/base/imu` | `sensor_msgs/Imu` | Estructura | giro Z del MPU6050 (`base_driver_node`, frame `imu_link`) |
| `/base/emergency_stop`, `/base/start_button`, `/base/set_led_state` | | Estructura | falta |
| `/tf_static` (URDF) | | Estructura (`robot_state_publisher`) | `andesrobot_description` |

Si `/cmd_vel` deja de llegar 0,5 s, el firmware deja de mover las ruedas y avisa
`cmd_vel_timeout`, pero **no frena**: los motores quedan sueltos y Martha rueda por inercia (en la
tesis, ~17 cm tras un cero a 0,35 m/s). Detalle en el [firmware](firmware/README.md#qué-pasa-si-deja-de-llegar-cmd_vel).

---

## 7. Estado y lo que falta

| Disponible | Por completar |
|---|---|
| Firmware de la tesis preparado para el jurado (`d9a2d19`) y sketches de prueba | Soldar el divisor de batería y el comparador de sobrecorriente |
| Siete diagramas eléctricos, inventario, pines y conexiones | CAD mecánico nativo |
| [Proyecto KiCad de la PCB](docs/hardware/pcb/README.md), Gerbers y BOM de la placa | Comprobar que los Gerbers (31/07/2026) correspondan al PCB editable |
| URDF de Martha tal como está construida (torre, elevador de la garra, LiDAR girado 180°) | Consumos medidos y datos completos de batería |
| Fotografías e inventario de pruebas físicas | Probar `andesrobot_base_driver` en Martha (los nombres cambiaron respecto a la tesis) |
| Driver de la base en ROS con los nombres del contrato (`andesrobot_base_driver`) | |

Lo que viene en ROS, en este orden aproximado:

1. Probar `andesrobot_base_driver` en Martha: la prueba de la arquitectura (`/cmd_vel` a 0,2 m/s
   durante 5 s → avanza ~1 m y `/base/odom` marca cerca de 1 m), de lado y girando.
2. Botón de emergencia (`/base/emergency_stop`, que `base_driver_node` todavía no escucha), botón
   de inicio y luces con sus nodos.

Detalle en [estado y pendientes](docs/estado_y_pendientes.md).

---

[Procedencia de los archivos](docs/procedencia.md) · [Cómo subir cambios](docs/publicacion.md)
