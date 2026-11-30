[← Inicio](../../README.md)

# Integración con ROS 2

```text
/cmd_vel → base_driver_node → serie → ESP32 → control de ruedas
ESP32 → velocidad del cuerpo y giro Z → base_driver_node → /base/wheel_odom + /base/imu
/base/wheel_odom + /base/imu → odom_ekf_node → /base/odom + TF odom → base_footprint
RPLIDAR → /nav/scan (lo configura Navegación)
```

El puente serie y el EKF de la tesis (`martha_nav`, commit `d9a2d19`) ya no están aquí como copias:
son el paquete [andesrobot_base_driver](../../ros2_ws/src/andesrobot_base_driver/README.md), con los
nombres del contrato. Allí están el **protocolo serie**, los tópicos, los frames y qué pasa si deja
de llegar `/cmd_vel`.

Queda como referencia [rplidar.yaml](config/rplidar.yaml), la configuración del RPLIDAR A2M8 en la
tesis. Deja `flip_x_axis: false` porque el giro de 180° del LiDAR ya está en el URDF: voltearlo
también en el driver lo giraría dos veces. El LiDAR de Martha lo lanza Navegación
(`andesrobot_navigation/launch/lidar.launch.py`).
