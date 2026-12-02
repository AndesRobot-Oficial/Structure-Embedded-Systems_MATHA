[← Inicio](../README.md)

# Firmware ESP32

El sketch está en [firmware.ino](firmware.ino), junto a [control.h](control.h) y [sensors.h](sensors.h).
La carpeta y el sketch se llaman `firmware`, como requiere Arduino.

Es la revisión del repo de la tesis `martha_nav` preparada para presentar a Martha ante el jurado: rama
`feat/sim2d-training`, commit `d9a2d19` (30 de noviembre de 2026). Reemplaza la copia de `c8faa84`
(21 de octubre). Los cambios salen de medir a Martha **en el piso**, con su peso y la torre
(2026-11-25; detalle en `docs/dinamica-real.md` de la tesis):

- **Arranque en el piso.** El feedforward se había calibrado con las ruedas en el aire; en el piso
  las ruedas lentas no arrancaban y pitaban. `PWM_START` sube de 4 a 40, `Ki` de 1,6 a 4 y
  `PWM_MIN` de 8 a 20.
- **Empuje anti-atasco.** Si una rueda va a menos de la mitad de su referencia, su PWM sube
  400/s (hasta 200 más) y se retira a 800/s cuando la alcanza.
- **Rueda trabada.** Una rueda que lleva 1,5 s empujando a tope (PWM 255) sin moverse se da por
  perdida: queda suelta 1 s, avisa `wheel_stall_fl` (`_fr`, `_rl`, `_rr`) y vuelve a intentar.
  Antes, con las cuatro trabadas, los motores pitaban y se calentaban sin límite.
- **Anti-windup sobre la salida total** (feedforward + empuje + PI), no solo sobre el PI.
- **Corte de batería** a 12,5 V y rearme a 13,0 V (antes 11,0 / 11,5 V). Sigue sin efecto
  mientras el divisor no esté soldado (ver abajo).
- **Parar es soltar.** Con referencia cero la rueda queda suelta (coast), sin freno. Se probó
  frenar y se quitó el 2026-11-27 porque arruinaba la política; Martha rueda por inercia después
  de un cero.

## Funciones

- Cinemática directa e inversa de cuatro ruedas mecanum.
- PI por rueda **sobre un feedforward** (RPM ≈ 1,15 · (PWM − 4) en el aire, más el arranque en el
  piso), con limitación de integral ante saturación de la salida total.
- Empuje anti-atasco y abandono de una rueda trabada a tope (`wheel_stall_*`).
- Motores en **slow decay** (una entrada en alto y el PWM invertido en la otra: manejar y frenar).
  En fast decay los motores no arrancaban por debajo de PWM ~130.
- Encoders en cuadratura con PCNT y giro Z del MPU6050 (la IMU va montada de lado: el giro del
  robot sale del eje X del sensor, registro `0x43`).
- Comandos seriales y reporte de velocidades a ROS 2 (protocolo en el driver del PC,
  [andesrobot_base_driver](../ros2_ws/src/andesrobot_base_driver/README.md#protocolo-serie)).
- Timeout de comando (`CMD_TIMEOUT_MS = 500`): ver abajo.

## Qué pasa si deja de llegar `cmd_vel`

A los 500 ms sin `cmd_vel` el firmware deja de controlar las ruedas, borra las referencias y manda
`cmd_vel_timeout` por serial. **No frena:** los drivers quedan despiertos con las dos entradas en
cero, o sea con los motores sueltos, y Martha sigue rodando por inercia hasta pararse sola. Lo
mismo pasa con un `cmd_vel,0,0,0`. En la tesis se midió, a 0,35 m/s hacia adelante, una rodada de
~17 cm después del cero sin freno, contra ~7 cm frenando (2026-11-25). Si el corte es porque
`/cmd_vel` dejó de llegar, antes de eso Martha sigue 500 ms al último comando (a 0,35 m/s, otros
~17 cm, deducido del código, no medido). Quien necesite una parada corta (emergencia)
tiene que frenar por otro lado: el firmware hoy no lo hace.

## Parámetros de esta revisión

| Parámetro | Valor |
|---|---|
| Radio de rueda | 0,075 m |
| lx + ly | 0,385 m |
| Cuentas por vuelta | 3200 (64 CPR × 50:1) |
| Kp / Ki | 1,0 / 4,0 (sobre el feedforward) |
| Feedforward | `PWM_START` 40 + RPM / 1,15 |
| Anti-atasco | menos del 50 % de la referencia: +400 PWM/s, hasta +200; retiro a 800/s |
| Rueda trabada | 1,5 s a PWM 255 → suelta 1 s y `wheel_stall_*` |
| Signos de motores (FL, FR, RL, RR) | +1, −1, +1, −1 |
| Signos de encoders (FL, FR, RL, RR) | −1, +1, −1, +1 |
| Techo de vx y vy / wz | 1,0 m/s / 2,0 rad/s |
| Zona muerta | 0,01 m/s y 0,02 rad/s = parar; PWM < 20 no se aplica |
| Control / reporte odométrico | 100 Hz / 50 Hz |
| Timeout de `cmd_vel` | 500 ms, sin freno (motores sueltos) |
| Batería (si `BATTERY_SENSE`) | corta a 12,5 V, rearma a 13,0 V |
| Serial | 115200 baudios |

> **Sin protecciones todavía.** El divisor de batería y el comparador de sobrecorriente no están
> soldados, así que `BATTERY_SENSE` y `OVERCURRENT_SENSE` están en `false`: **nada detiene el robot
> con la batería baja ni mide la corriente de los motores** (lo único que limita un motor trabado
> es soltar la rueda tras 1,5 s a tope). Se activan cuando se monten (ver
> [revisión eléctrica](../docs/hardware/electrica/revision_plano.md)).

## Sketches de prueba

Para la puesta en marcha, uno por carpeta (Arduino exige que la carpeta se llame igual que el
`.ino`). Primero con las ruedas en el aire.

| Sketch | Para qué |
|---|---|
| [motor_test](motor_test/motor_test.ino) | Mover las ruedas sin encoders (lazo abierto), con el mismo protocolo serial |
| [motor_serial_test](motor_serial_test/motor_serial_test.ino) | Mandar un PWM a cada motor por serial |
| [encoder_test](encoder_test/encoder_test.ino) | Leer los encoders y barrer el PWM; `d` cambia entre fast y slow decay |
| [imu_test_uno](imu_test_uno/imu_test_uno.ino) | Probar el MPU6050 con un Arduino UNO |

## Compilar y cargar

Arduino-ESP32 **3.x** (usa `driver/pulse_cnt.h` y la API LEDC nueva); placa ESP32 DOIT DevKit V1.
Desde la raíz del repositorio:

```bash
arduino-cli compile --fqbn esp32:esp32:esp32doit-devkit-v1 firmware
```

```bash
arduino-cli upload --fqbn esp32:esp32:esp32doit-devkit-v1 -p /dev/martha_esp32 firmware
```

Sin las reglas udev, el puerto es el `/dev/ttyUSB*` del ESP32 (`./robot.sh puertos`): `-p /dev/ttyUSB0`.
Para usar el puerto desde el PC, tu usuario tiene que estar en el grupo `dialout`
(`sudo usermod -aG dialout $USER` y volver a iniciar sesión).

Después de cargarlo, seguir la [puesta en marcha](../docs/puesta_en_marcha.md).
