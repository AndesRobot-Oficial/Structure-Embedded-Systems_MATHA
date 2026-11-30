import os

# Las pruebas que crean nodos no deben hablar con una simulación o un robot de esta red:
# recibirían sus mensajes y podrían publicar en su /cmd_vel.
os.environ['ROS_DOMAIN_ID'] = '97'
