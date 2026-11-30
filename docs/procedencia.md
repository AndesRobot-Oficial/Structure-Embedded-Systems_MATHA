# Procedencia de archivos

| Material | Procedencia |
|---|---|
| Diagramas eléctricos | Siete PNG aportados por el equipo |
| PCB | Proyecto KiCad, librerías y Gerbers aportados en la carpeta del repositorio |
| Firmware | `martha_nav` en d9a2d19 (rama `feat/sim2d-training`, 30/11/2026), la versión del jurado; antes c8faa84 (21/10/2026). `sensors.h` y los sketches de prueba siguen como en c8faa84: en la tesis solo cambiaron comentarios |
| ROS | `andesrobot_base_driver`: puente serie, EKF y sus pruebas de `martha_nav` d9a2d19, con los nombres del contrato. `docs/integracion_ros2/config/rplidar.yaml`: copia de d9a2d19 |
| URDF | repo Navegation, commit dc1ee63 (`ros2_ws/src/andesrobot_description`), con el LiDAR (0.195 m, girado 180°) y el elevador de la garra de `martha_nav` d9a2d19 |
| Evidencias | Cuatro fotografías seleccionadas por el equipo y video local |
| Portada | Ilustración conceptual vectorial creada para la documentación |

[Manifiesto de archivos](manifest_archivos.json): huellas SHA-256 de los materiales de diseño, código y medios presentes. Los archivos originales de PCB, firmware, diagramas, fotos y video se conservaron sin modificar su contenido. La carpeta PCB se reubicó conservando sus rutas internas y el video se renombró para su publicación.

La documentación se organiza para el proyecto de MARTHA orientado a RoboCup. No se asignó una nueva licencia ni se modificó la autoría del material aportado.
