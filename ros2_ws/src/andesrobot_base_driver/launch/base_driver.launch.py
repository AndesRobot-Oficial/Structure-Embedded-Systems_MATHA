"""La base de Martha en ROS: base_driver_node (puente serie con el ESP32) + odom_ekf_node (EKF).

    ros2 launch andesrobot_base_driver base_driver.launch.py
    ros2 launch andesrobot_base_driver base_driver.launch.py port:=/dev/ttyUSB0   (sin reglas udev)

Entra /cmd_vel; salen /base/wheel_odom, /base/imu, /base/odom y la TF odom -> base_footprint.
Con modelo:=true (por defecto) arranca también robot_state_publisher con el URDF de Martha: el EKF
necesita la TF base_footprint -> imu_link, y sin ella deja la IMU afuera SIN avisar. modelo:=false
si otro launch ya lo corre. Si el puerto no abre, base_driver_node termina y apaga todo el launch.
"""
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, Shutdown
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument('port', default_value='/dev/martha_esp32',
                              description='puerto serie del ESP32 (el nombre fijo de docker/udev)'),
        DeclareLaunchArgument('modelo', default_value='true',
                              description='true = también robot_state_publisher con el URDF'),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(PathJoinSubstitution(
                [FindPackageShare('andesrobot_description'), 'launch', 'rsp.launch.py'])),
            condition=IfCondition(LaunchConfiguration('modelo'))),
        Node(package='andesrobot_base_driver', executable='base_driver_node', output='screen',
             parameters=[{'port': LaunchConfiguration('port')}],
             # Sin el driver, el EKF solo no sirve: si termina (puerto, Ctrl+C), termina todo.
             on_exit=Shutdown(reason='terminó base_driver_node')),
        Node(package='robot_localization', executable='ekf_node', name='odom_ekf_node',
             output='screen',
             parameters=[PathJoinSubstitution(
                 [FindPackageShare('andesrobot_base_driver'), 'config', 'odom_ekf.yaml'])],
             remappings=[('odometry/filtered', '/base/odom')]),
    ])
