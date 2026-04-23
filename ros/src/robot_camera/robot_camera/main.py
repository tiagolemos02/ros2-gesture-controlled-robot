from robot_camera.submodules.helper import process_angles, show_direction, show_arm_angles, get_arm_angles
import cv2                                      # OpenCV
import mediapipe as mp
from cv_bridge import CvBridge                  # camada de tradução OpenCV <--> ROS2
import rclpy
import argparse                                 # habilita argumentos em linha de comando
from rclpy.node import Node
from sensor_msgs.msg import Image               # formato de mensagens de imagem no ROS2
from geometry_msgs.msg import Twist


renderer = mp.solutions.drawing_utils
pose_handler = mp.solutions.pose
pose = pose_handler.Pose(min_detection_confidence=0.5, min_tracking_confidence=0.5)

# a origem da câmera precisa ser
# passada como argumento quando
# este nó for inicializado:

# para webcam:      --source 0
# para câmera IP:   --source http://192.168.0.xxx

class CameraNode(Node):
    def __init__(self, source):
        super().__init__('robot_camera')
        
        self.last_direction = ''
        self.direction = 'NOTHING'
        
        self.camera_publisher = self.create_publisher(Image, '/image_raw', 1)
        self.cmd_vel_publisher = self.create_publisher(Twist, '/atc/orders', 10)

        self.camera = cv2.VideoCapture(source)
        if not self.camera.isOpened():
            self.get_logger().error(f'FAILED to get video from {source}')
            rclpy.shutdown()
        
        # se chegamos aqui a câmera foi
        # detectada e o nó pode ser enfim
        # inicializado. Quem vai realmente
        # capturar as imagens é o OpenCV,
        # não o ROS2. Por isso precisamos
        # do bridge.

        self.timer = self.create_timer(0.01, self.get_frame)
        self.bridge = CvBridge()

    # get_frame é o callback responsável
    # por efetivamente obter as imagens.

    def get_frame(self):
        ret, frame = self.camera.read()
        if ret:
            image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            image.flags.writeable = False
            results = pose.process(image)
            image.flags.writeable = True
            image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
            
            try:
                joints = results.pose_landmarks.landmark
                left_arm_angles = get_arm_angles(joints[12], joints[14], joints[16])
                right_arm_angles = get_arm_angles(joints[11], joints[13], joints[15])

                # descomente as linhas abaixo para
                # visualizar as coordenadas e os
                # ângulos dos ombros e cotovelos

                renderer.draw_landmarks(image, results.pose_landmarks, pose_handler.POSE_CONNECTIONS)
                image = show_arm_angles(image, joints)

                self.direction = process_angles(left_arm_angles, right_arm_angles)
            except:
                # se estamos aqui é porque
                # nenhum humano foi detectado
                self.direction = 'NOTHING'
            finally:
                if self.direction != self.last_direction:
                    self.control()
                    self.last_direction = self.direction
                
                image = show_direction(image, self.direction)
                image = cv2.resize(image, (240, 180), interpolation=cv2.INTER_NEAREST)
                msg = self.bridge.cv2_to_imgmsg(image, encoding='bgr8')
                self.camera_publisher.publish(msg)
        else:
            self.get_logger().error('FAILED to capture image')


    def control(self):
        msg = Twist()
        if self.direction == 'GO_AHEAD':
            msg.linear.x = 1.0
            msg.angular.z = 0.0
        elif self.direction == 'GO_LEFT':
            msg.linear.x = 0.2
            msg.angular.z = 1.0
        elif self.direction == 'GO_RIGHT':
            msg.linear.x = 0.2
            msg.angular.z = -1.0
        else:
            msg.linear.x = 0.0
            msg.angular.z = 0.0
        self.cmd_vel_publisher.publish(msg)


def main(args=None):
    parser = argparse.ArgumentParser(description='Robot IP Camera')
    parser.add_argument('--source',
        type=str,
        required=True,
        help='Source of the camera feed (0 for webcam, IP address with http for IP camera)'
    )
    
    cli_args = parser.parse_args()
    rclpy.init(args=args)
    node = CameraNode(cli_args.source)
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.camera.release()
        cv2.destroyAllWindows()
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
