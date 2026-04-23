import cv2
import math
import numpy as np

# constantes ####################################################################################

font = cv2.FONT_HERSHEY_SIMPLEX                     # fonte do texto
green = (0, 255, 0)
red = (255, 255, 0)
black = (0, 0, 0)
fill = -1


# classes ######################################################################################

class Point:
    def __init__(self, x, y):
        self.x = x
        self.y = y


# helpers ######################################################################################

def get_angle_between(A, B, C):
    # descobre o ângulo entre os pontos ABC:
    # A -- B
    #     /
    #    C
    # com o ponto B sendo o centro. O cálculo
    # usa o produto interno para obter o ângulo.
    try:
        vector_AB = (A.x - B.x, A.y - B.y)
        vector_CB = (C.x - B.x, C.y - B.y)
        dot_product = vector_AB[0] * vector_CB[0] + vector_AB[1] * vector_CB[1]

        magnitude_AB = np.sqrt(vector_AB[0]**2 + vector_AB[1]**2)
        magnitude_CB = np.sqrt(vector_CB[0]**2 + vector_CB[1]**2)

        angle = int(np.degrees(math.acos(dot_product / (magnitude_AB * magnitude_CB))))
        return angle
    
    except Exception as e:
        print(f'get_angle_between FAILED: {e}')
        return 180


def get_arm_angles(shoulder, elbow, wrist):
    sky = Point(shoulder.x, 0)
    return [
        get_angle_between(sky, shoulder, elbow),
        get_angle_between(shoulder, elbow, wrist)
    ]


def get_coordinates(shoulder, elbow, wrist, width=640, height=480):
    return [
        (int(width*shoulder.x), int(height*shoulder.y)),
        (int(width*elbow.x), int(height*elbow.y)),
        ((int(width*wrist.x), int(height*wrist.y)))
    ]


def get_text_coordinates(coordinates):
    offset = -15
    return (coordinates[0] + offset, coordinates[1])  


def is_around(value, target, tolerance):
    return (
        value >= (target  - tolerance) and
        value <= (target + tolerance)
    )

def is_less_than(value, target):
    return value <= target   

def process_angles(left_angles, right_angles):
    [left_shoulder, left_elbow] = left_angles
    [right_shoulder, right_elbow] = right_angles

    elbow_tolerance = 30
    shoulder_tolerance = 40

    if(
        is_around(left_shoulder, 90, shoulder_tolerance) and
        is_around(right_shoulder, 90, shoulder_tolerance)
    ):
        if(
            is_less_than(left_elbow, 120) and
            is_around(right_elbow, 180, elbow_tolerance)
        ): return 'GO_LEFT'

        if(
            is_around(left_elbow, 180, elbow_tolerance) and
            is_less_than(right_elbow, 120)
        ): return 'GO_RIGHT'

        if(
            is_less_than(left_elbow, 120) and
            is_less_than(right_elbow, 120)
        ): return 'GO_AHEAD'

    return 'STOP'
    

def show_direction(image, direction):
    image = cv2.rectangle(image, (10, 20), (190, 60), black, fill)
    image = cv2.putText(image, str(direction), (20, 50), font, 1, green, 2, cv2.LINE_AA)
    return image
    

def show_arm_angles(image, joints):
    left_arm_angles = get_arm_angles(joints[12], joints[14], joints[16])
    right_arm_angles = get_arm_angles(joints[11], joints[13], joints[15])
    left_arm_coordinates = get_coordinates(joints[12], joints[14], joints[16])
    right_arm_coordinates = get_coordinates(joints[11], joints[13], joints[15])

    for i in range(0, 2):
        image = cv2.circle(image, left_arm_coordinates[i], 25, black, fill)
        image = cv2.putText(image, str(left_arm_angles[i]), get_text_coordinates(left_arm_coordinates[i]), font, 0.5, green, 1, cv2.LINE_AA)

        image = cv2.circle(image, right_arm_coordinates[i], 25, black, fill)
        image = cv2.putText(image, str(right_arm_angles[i]), get_text_coordinates(right_arm_coordinates[i]), font, 0.5, red, 1, cv2.LINE_AA)

    return image