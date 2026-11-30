from glob import glob

from setuptools import setup

package_name = 'andesrobot_base_driver'

setup(
    name=package_name,
    version='1.0.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        ('share/' + package_name + '/launch', glob('launch/*.py')),
        ('share/' + package_name + '/config', glob('config/*.yaml')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Mocolax',
    maintainer_email='nicolas58david@hotmail.com',
    description='Driver de la base de Martha: puente serie con el ESP32 y EKF de odometría.',
    license='Apache-2.0',
    # ros2 run andesrobot_base_driver base_driver_node
    entry_points={'console_scripts': [
        'base_driver_node = andesrobot_base_driver.base_driver:main',
    ]},
)
