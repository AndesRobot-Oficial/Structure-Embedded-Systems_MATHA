# Puertos fijos de Martha (udev)

El ESP32 de la base y el RPLIDAR A2M8 aparecen los dos como `/dev/ttyUSBx`, y el número cambia
según el orden en que se conectan. Con la regla de `99-martha.rules` quedan siempre como
**`/dev/martha_esp32`** y **`/dev/martha_lidar`**. Cada uno se reconoce por su chip USB-serie: el
ESP32 trae un CH340 (`1a86:7523`, sin número de serie) y el adaptador del LiDAR un CP2102
(`10c4:ea60`) con número de serie propio. El archivo explica cada parte.

La regla es la misma en los repos de Estructura y de Navegación (el ESP32 es de Estructura y el
LiDAR de Navegación, pero en el laptop se instala un solo archivo). Si la cambias, cópiala al otro.

1. Instala la regla en el laptop de Martha (no en el contenedor):
   ```bash
   sudo cp docker/udev/99-martha.rules /etc/udev/rules.d/
   ```
   ```bash
   sudo udevadm control --reload-rules && sudo udevadm trigger
   ```
2. Comprueba que aparezcan los dos:
   ```bash
   ls -l /dev/martha_esp32 /dev/martha_lidar
   ```

Si cambias el ESP32 o el adaptador del LiDAR, corre `./robot.sh puertos` (muestra cada
`/dev/ttyUSBx` con su `idVendor`, `idProduct` y `serial`; desconecta uno para saber cuál es cuál),
actualiza los datos en `99-martha.rules` y vuelve a instalarla.

Mientras tanto se puede usar el puerto directo: `ESP32=/dev/ttyUSB0 ./robot.sh serial`.
