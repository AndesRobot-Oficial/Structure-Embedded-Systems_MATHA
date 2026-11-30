# Estado del desarrollo para RoboCup

## Material disponible

- Siete diagramas eléctricos de potencia, motores y sensores.
- Proyecto KiCad, esquemático, PCB, librerías y ZIP de Gerbers.
- Firmware ESP32 e interfaces ROS como base de integración. El firmware es el de la tesis
  preparado para el jurado (`martha_nav` d9a2d19): compila, pero esta copia no se ha
  cargado ni probado en el robot desde este repo.
- Driver de la base en ROS (`andesrobot_base_driver`): el puente serie y el EKF de la tesis con
  los nombres del contrato. Sus pruebas sin hardware pasan; no se ha probado en el robot.
- URDF con la torre, el elevador de la garra y el LiDAR a 0.195 m girado 180° (pruebas de
  `test_urdf.py` y `check_urdf` pasan; no se ha revisado en Gazebo).
- Inventario de componentes, conexiones, cuatro fotos y un video de MARTHA.

## Próximas tareas

- [ ] Definir con el equipo la categoría, edición y requisitos de RoboCup que guiarán la integración.
- [ ] Revisar el diseño de PCB, completar resistencias sin valor y ejecutar ERC/DRC.
- [ ] Generar Gerbers desde la revisión aprobada; comprobar el ZIP aportado antes de reutilizarlo.
- [ ] Conciliar la etiqueta de potencia `+12V` de KiCad con la batería indicada como 15 V en los diagramas.
- [ ] Verificar GPIO23, adaptación de niveles de encoders y rango de medición de batería.
- [ ] Registrar qué circuitos están montados y qué protecciones se han comprobado.
- [ ] Confirmar firmware cargado, signos de ruedas, límites, ganancias PI y calibración de sensores.
- [ ] Parada corta: al vencer el timeout de `cmd_vel` (500 ms) o con un cero, el firmware suelta los
  motores y Martha rueda por inercia (~17 cm a 0,35 m/s en la tesis). Si la competencia o la
  emergencia piden parar en seco, hay que frenar en otro lado (botón de emergencia, freno solo en
  el timeout) y medirlo.
- [x] Driver único de la base: el puente serie de la tesis, no micro-ROS. Es el paquete
  `andesrobot_base_driver` (nombres del contrato); falta probarlo en Martha.
- [ ] `/base/emergency_stop`: el contrato dice que `base_driver_node` lo escucha; todavía no.
- [ ] Volver a pesar a Martha con el elevador de la garra y medir el alto real de sus motores.
- [ ] Completar capacidad de batería, consumos, autonomía, conectores y calibres.
- [ ] Confirmar modelos y montaje de las dos RealSense representadas en el diagrama.
- [ ] Incorporar el diseño mecánico editable cuando esté disponible.

La documentación describe el estado disponible del proyecto. La preparación para la competencia requiere comprobar la plataforma y los requisitos de la categoría elegida.
