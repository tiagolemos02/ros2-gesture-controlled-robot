# ROS2 Example Robot

Apenas um projeto simples de um robô em ROS.

## Uso básico

```cmd
source install/setup.bash
ros2 launch robot_main robot.launch.py
```

Estes dois comandos configuram as variáveis de ambiente do projeto
e inicializa o nó do robô com base na descrição fornecida nos
arquivos URDF. A partir daí, para visualizar o robô no Rviz2, basta
correr o comando `rviz2` em outro terminal.

O Rviz vai estar à escuta de qualquer nó existente na rede, portanto
é esperado que ele detecte o `robot_main` automaticamente. Para
poupar o trabalho de configurar tudo o que ele deve mostrar, você
pode rodar o comando:

```cmd
rviz2 -d src/robot_main/config/view_robot.rviz
```

Se por acaso o Rviz reclamar que não recebeu um referencial inicial
de posicionamento das juntas do robô, execute o comando a seguir
e configure manualmente a posição de cada parâmetro:

```cmd
ros2 run joint_state_publisher_gui joint_state_publisher_gui
```

## Executando a simulação

O robô pode ser posto em ação no Gazebo iniciando-se nó do robô com
a flag `use_sim_time = true` e o comando `ros2 launch gazebo_ros`.
A flag faz xxxx, enquanto o comando seguinte inicia o gazebo com as
pré-definições necessárias para comunicar-se com nós ROS2.

```cmd
source install/setup.bash
ros2 launch robot_main robot.launch.py use_sim_time:=true                                //terminal 1
ros2 launch gazebo_ros gazebo.launch.py                                                     //terminal 2
```

A partir daí resta inserir o robô no gazebo. Observe que abaixo
`some_robot_name` é um nome aleatório, e que serve apenas para
identificar o robô dentro do Gazebo.

```cmd
ros2 run gazebo_ros spawn_entity.py -topic robot_description -entity some_robot_name     //terminal 3
```

Por fim, execute o teleop_keyboard para conseguir enviar comandos
para o robô no gazebo:

```cmd
ros2 run teleop_twist_keyboard teleop_twist_keyboard
```

**Fazer todos estes passos no entanto é relativamente entediante**.
Para encurtar o processo, pode-se simplesmente rodar um script
já pronto que corre todos estes comandos de uma vez:

```cmd
source install/setup.bash
ros2 launch robot_main simulation.launch.py
```

Este script ainda carrega o obstacles.world para um ambiente de
simulação já com algumas coisas dentro.


## Câmera

Para inicializar o nó da câmera:
```
ros2 run robot_camera camera_node --source 0                            //PARA WEBCAM
ros2 run robot_camera camera_node --source http://192.168.1.218         //PARA CÂMERA IP
```

Para visualizar a mensagem publicada:
```
ros2 run rqt_image_view rqt_image_view
```

escoha o tópico /image_raw e seja feliz.