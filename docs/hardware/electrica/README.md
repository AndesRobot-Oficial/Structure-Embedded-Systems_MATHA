[← Inicio](../../../README.md)

# Eléctrica

**De la batería a cada rueda:** distribución de potencia, control y conexiones de la base MARTHA.

[![Distribución general de potencia de MARTHA](esquematicos/01_distribucion_potencia.png)](esquematicos/README.md)

| Consultar el diseño | Preparar el montaje |
|---|---|
| **[Atlas de diagramas](esquematicos/README.md)**<br>Vista general, cuatro motores y sensores. | **[Cableado](cableado/README.md)**<br>Las 51 conexiones por circuito, pines y colores. |
| **[Tabla de conexiones CSV](cableado/tabla_conexiones.csv)**<br>Origen, destino y observaciones. | **[Revisión eléctrica](revision_plano.md)**<br>Diferencias y datos que falta verificar. |
| **[Materiales](../bom/componentes.csv)**<br>Componentes y cantidades. | **[Presupuesto de potencia](presupuesto_potencia.csv)**<br>Plantilla con consumos pendientes de medición. |

## Dominios de alimentación

| Dominio | Alimenta | Dato documentado |
|---|---|---|
| Batería | Cuatro drivers de motor | 14,4 V; capacidad pendiente |
| Salidas de drivers | Motores y encoders asociados | Motores nominales de 12 V; encoders a 5 V en el diagrama |
| USB del PC | ESP32 y LiDAR | Alimentación y datos |

Los PNG son diagramas de conexión aportados por el equipo. El [proyecto PCB editable](../pcb/README.md) está incluido. Los puntos de integración, calibres, protecciones y adaptación de nivel están en [revisión eléctrica](revision_plano.md).
