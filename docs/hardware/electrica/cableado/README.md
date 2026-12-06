[← Eléctrica](../README.md)

# Cableado

Lista de las **51 conexiones** de la base de Martha, agrupadas por circuito, en el orden
en que se arma y se revisa el robot. Los mismos datos están en
[`tabla_conexiones.csv`](tabla_conexiones.csv) para filtrarlos en una planilla; **si cambias una
conexión, cámbiala en el CSV y en esta página**.

Fuente: los [diagramas eléctricos](../esquematicos/README.md) y el [firmware](../../../../firmware/README.md).
Los puntos pendientes están en la [revisión eléctrica](../revision_plano.md).

## Cómo leer la tabla

- **Desde → Hacia** sigue el sentido de la señal o de la corriente: la batería alimenta al
  driver, el ESP32 manda el PWM al driver, el encoder manda su señal al ESP32.
- **Las ruedas** se nombran por su posición, mirando el robot desde arriba con el frente hacia
  adelante:

  | Nombre | Rueda |
  |---|---|
  | FL | delantera izquierda (*front left*) |
  | FR | delantera derecha (*front right*) |
  | RL | trasera izquierda (*rear left*) |
  | RR | trasera derecha (*rear right*) |

- Una fila es una **conexión**, no un cable: por ejemplo, nSLEEP es una sola señal aunque llegue a
  los cuatro drivers.

## Resumen

| Circuito | Conexiones |
|---|:-:|
| [Potencia](#1-potencia) | 8 |
| [Control de motores](#2-control-de-motores) | 9 |
| [Motores](#3-motores) | 8 |
| [Encoders](#4-encoders) | 16 |
| [IMU](#5-imu) | 4 |
| [Protecciones](#6-protecciones) | 2 |
| [USB del PC](#7-usb-del-pc) | 4 |
| **Total** | **51** |

### Pines del ESP32 por rueda

| Señal | FL | FR | RL | RR |
|---|:-:|:-:|:-:|:-:|
| Encoder A | 12 | 36 | 4 | 21 |
| Encoder B | 13 | 39 | 16 | 22 |
| PWM IN1 | 27 | 32 | 15 | 18 |
| PWM IN2 | 14 | 33 | 2 | 19 |

Compartidos: GPIO17 = nSLEEP de los 4 drivers · GPIO25/26 = SDA/SCL de la IMU · GPIO23 =
sobrecorriente · GPIO34 = batería.

### Código de colores

Son los colores de fábrica del cable del motor Pololu 37D con encoder (6 hilos):

| Color | Uso |
|---|---|
| Rojo | Motor, terminal + |
| Negro | Motor, terminal − |
| Azul | VCC del encoder (5 V) |
| Verde | GND del encoder |
| Amarillo | Salida A del encoder |
| Blanco | Salida B del encoder |

Si un motor gira al revés no hace falta recablear: el sentido de cada motor y encoder lo corrigen
los signos del [firmware](../../../../firmware/README.md).

## 1. Potencia

La batería de 14,4 V alimenta directamente los cuatro drivers. Todos comparten la tierra (GND común).

| Desde | Hacia | Señal |
|---|---|---|
| Batería + | Driver FL VIN | Potencia |
| Batería + | Driver FR VIN | Potencia |
| Batería + | Driver RL VIN | Potencia |
| Batería + | Driver RR VIN | Potencia |
| GND común | Driver FL GND | Retorno |
| GND común | Driver FR GND | Retorno |
| GND común | Driver RL GND | Retorno |
| GND común | Driver RR GND | Retorno |

## 2. Control de motores

El ESP32 manda dos señales PWM a cada driver (IN1 e IN2: con ellas elige la velocidad y el sentido) y una sola señal nSLEEP que despierta los cuatro drivers a la vez.

| Desde | Hacia | Señal | Nota |
|---|---|---|---|
| ESP32 GPIO17 | nSLEEP de los 4 drivers | Habilitación | Una sola señal compartida |
| ESP32 GPIO27 | Driver FL IN1 | PWM IN1 |  |
| ESP32 GPIO14 | Driver FL IN2 | PWM IN2 |  |
| ESP32 GPIO32 | Driver FR IN1 | PWM IN1 |  |
| ESP32 GPIO33 | Driver FR IN2 | PWM IN2 |  |
| ESP32 GPIO15 | Driver RL IN1 | PWM IN1 |  |
| ESP32 GPIO2 | Driver RL IN2 | PWM IN2 |  |
| ESP32 GPIO18 | Driver RR IN1 | PWM IN1 |  |
| ESP32 GPIO19 | Driver RR IN2 | PWM IN2 |  |

## 3. Motores

Cada driver alimenta su motor por OUT1 y OUT2.

| Desde | Hacia | Señal |
|---|---|---|
| Driver FL OUT1 | Motor FL terminal rojo | Salida motor |
| Driver FL OUT2 | Motor FL terminal negro | Salida motor |
| Driver FR OUT1 | Motor FR terminal rojo | Salida motor |
| Driver FR OUT2 | Motor FR terminal negro | Salida motor |
| Driver RL OUT1 | Motor RL terminal rojo | Salida motor |
| Driver RL OUT2 | Motor RL terminal negro | Salida motor |
| Driver RR OUT1 | Motor RR terminal rojo | Salida motor |
| Driver RR OUT2 | Motor RR terminal negro | Salida motor |

## 4. Encoders

Cada encoder toma 5 V del driver de su rueda y devuelve dos señales (A y B) al ESP32. Con ellas el firmware mide cuánto y hacia dónde giró la rueda.

| Desde | Hacia | Señal |
|---|---|---|
| Driver FL VCC 5 V | Encoder FL VCC azul | Alimentación encoder |
| Driver FL GND | Encoder FL GND verde | Retorno encoder |
| Encoder FL A amarillo | ESP32 GPIO12 | Encoder A |
| Encoder FL B blanco | ESP32 GPIO13 | Encoder B |
| Driver FR VCC 5 V | Encoder FR VCC azul | Alimentación encoder |
| Driver FR GND | Encoder FR GND verde | Retorno encoder |
| Encoder FR A amarillo | ESP32 GPIO36 | Encoder A |
| Encoder FR B blanco | ESP32 GPIO39 | Encoder B |
| Driver RL VCC 5 V | Encoder RL VCC azul | Alimentación encoder |
| Driver RL GND | Encoder RL GND verde | Retorno encoder |
| Encoder RL A amarillo | ESP32 GPIO4 | Encoder A |
| Encoder RL B blanco | ESP32 GPIO16 | Encoder B |
| Driver RR VCC 5 V | Encoder RR VCC azul | Alimentación encoder |
| Driver RR GND | Encoder RR GND verde | Retorno encoder |
| Encoder RR A amarillo | ESP32 GPIO21 | Encoder A |
| Encoder RR B blanco | ESP32 GPIO22 | Encoder B |

## 5. IMU

La MPU6050 se conecta al ESP32 por I2C (dos cables: SDA datos y SCL reloj) y se alimenta del mismo ESP32.

| Desde | Hacia | Señal |
|---|---|---|
| ESP32 alimentación | MPU6050 VCC | Alimentación |
| ESP32 GND | MPU6050 GND | Retorno |
| ESP32 GPIO25 | MPU6050 SDA | I2C SDA |
| ESP32 GPIO26 | MPU6050 SCL | I2C SCL |

## 6. Protecciones

Medición de batería y detección de sobrecorriente. Están en el diseño de la PCB pero **todavía no están soldadas**, y el firmware tiene apagadas sus comprobaciones (`BATTERY_SENSE` y `OVERCURRENT_SENSE` en `false`): hoy nada detiene el robot con la batería baja o con un motor trabado.

| Desde | Hacia | Señal | Nota |
|---|---|---|---|
| Comparador LM339 | ESP32 GPIO23 | Sobrecorriente | Incluido en el diseño PCB; no soldado todavía |
| Divisor batería | ESP32 GPIO34 | ADC batería | Incluido en el diseño PCB; no soldado todavía |

## 7. USB del PC

El laptop alimenta y se comunica con el ESP32 y el LiDAR por USB.

| Desde | Hacia | Señal | Nota |
|---|---|---|---|
| PC USB | ESP32 USB | Alimentación y serial |  |
| PC USB | RPLIDAR USB | Alimentación y datos |  |
| PC USB | RealSense 1 USB | Alimentación y datos | Variante del diagrama; montaje por confirmar |
| PC USB | RealSense 2 USB | Alimentación y datos | Variante del diagrama; montaje por confirmar |

## Calibres y largos

Todavía no están medidos. Al armar o revisar el arnés, anótalos en las columnas `calibre_awg` y
`longitud_cm` de [`tabla_conexiones.csv`](tabla_conexiones.csv).

> **Encoders a 5 V y ESP32 a 3,3 V:** los diagramas no muestran cómo se adapta el nivel de las
> señales A y B. Ver la [revisión eléctrica](../revision_plano.md).
