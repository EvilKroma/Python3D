import pyray as pr
import math
from pyray import Vector3

def initialize_camera():
    """Initialise la caméra 3D."""
    camera = pr.Camera3D(
        Vector3(5, 5, 5),    # position
        Vector3(0, 0, 0),    # cible
        Vector3(0, 1, 0),    # haut
        45,                  # fovy (champ de vision dans la direction y)
        pr.CAMERA_PERSPECTIVE
    )
    return camera

def update_camera_position(camera, movement_speed):
    """Met à jour la position de la caméra en fonction des touches pressées."""
    if pr.is_key_down(pr.KEY_W):
        camera.position.z -= movement_speed
    if pr.is_key_down(pr.KEY_S):
        camera.position.z += movement_speed
    if pr.is_key_down(pr.KEY_A):
        camera.position.x -= movement_speed
    if pr.is_key_down(pr.KEY_D):
        camera.position.x += movement_speed
    if pr.is_key_down(pr.KEY_Q):
        camera.position.y += movement_speed
    if pr.is_key_down(pr.KEY_E):
        camera.position.y -= movement_speed

def vector_length(vector):
    """Calcule la longueur d'un vecteur."""
    return math.sqrt(dot_product(vector, vector))

def vector_normalize(vector):
    """Normalise un vecteur pour obtenir un vecteur de longueur 1."""
    length = vector_length(vector)
    if length == 0:
        return Vector3(0, 0, 0)  # Éviter la division par zéro
    return Vector3(vector.x / length, vector.y / length, vector.z / length)

def dot_product(A, B):
    """Calcule le produit scalaire entre deux vecteurs A et B."""
    return (A.x * B.x) + (A.y * B.y) + (A.z * B.z)

def cross_product(A, B):
    """Calcule le produit vectoriel entre deux vecteurs A et B."""
    return Vector3(
        A.y * B.z - A.z * B.y,
        A.z * B.x - A.x * B.z,
        A.x * B.y - A.y * B.x
    )

def draw_vector_3(start, end, color, thickness=0.05, head_size_factor=0.1):
    """Dessine un vecteur en utilisant un cylindre et un cône."""
    direction = Vector3(end.x - start.x, end.y - start.y, end.z - start.z)
    length = vector_length(direction)
    
    if length == 0:
        return
    
    head_size = length * head_size_factor
    n_direction = vector_normalize(direction)
    
    arrow_start = Vector3(end.x - n_direction.x * head_size, 
                          end.y - n_direction.y * head_size, 
                          end.z - n_direction.z * head_size)
    
    # Corps de la flèche
    pr.draw_cylinder_ex(start, arrow_start, thickness, thickness, 8, color)
    # Tête de la flèche
    pr.draw_cylinder_ex(arrow_start, end, thickness * 3, 0, 8, color)

def draw_parallelogram(origin, vector_a, vector_b, color=pr.BLUE):
    """
    Dessine un parallélogramme défini par deux vecteurs à partir d'une origine.
    
    :param origin: Point d'origine du parallélogramme
    :param vector_a: Premier vecteur du parallélogramme
    :param vector_b: Deuxième vecteur du parallélogramme
    :param color: Couleur des lignes du parallélogramme
    """
    # Calcul des 4 sommets du parallélogramme
    point_a = Vector3(origin.x + vector_a.x, origin.y + vector_a.y, origin.z + vector_a.z)
    point_b = Vector3(origin.x + vector_b.x, origin.y + vector_b.y, origin.z + vector_b.z)
    point_c = Vector3(origin.x + vector_a.x + vector_b.x, 
                      origin.y + vector_a.y + vector_b.y, 
                      origin.z + vector_a.z + vector_b.z)
    
    # Dessiner les 4 côtés du parallélogramme
    pr.draw_line_3d(origin, point_a, color)      # Origine vers A
    pr.draw_line_3d(origin, point_b, color)      # Origine vers B
    pr.draw_line_3d(point_a, point_c, color)     # A vers C
    pr.draw_line_3d(point_b, point_c, color)     # B vers C
    
    # Dessiner les vecteurs avec des couleurs différentes
    draw_vector_3(origin, point_a, pr.RED, 0.03)    # Vecteur A en rouge
    draw_vector_3(origin, point_b, pr.GREEN, 0.03)  # Vecteur B en vert
    
    # Optionnel: dessiner le vecteur diagonal
    draw_vector_3(origin, point_c, pr.PURPLE, 0.02)  # Diagonale en violet
    
    # Dessiner les points
    pr.draw_sphere(origin, 0.05, pr.BLACK)
    pr.draw_sphere(point_a, 0.04, pr.RED)
    pr.draw_sphere(point_b, 0.04, pr.GREEN)
    pr.draw_sphere(point_c, 0.04, pr.PURPLE)

def calculate_parallelogram_area(vector_a, vector_b):
    """
    Calcule l'aire du parallélogramme défini par deux vecteurs.
    L'aire = ||A × B|| (norme du produit vectoriel)
    
    :param vector_a: Premier vecteur
    :param vector_b: Deuxième vecteur
    :return: Aire du parallélogramme
    """
    cross_prod = cross_product(vector_a, vector_b)
    area = vector_length(cross_prod)
    return area

def draw_surface_info(vector_a, vector_b, x=10, y=10):
    """
    Affiche les informations sur la surface à l'écran.
    """
    area = calculate_parallelogram_area(vector_a, vector_b)
    
    # Informations sur les vecteurs
    length_a = vector_length(vector_a)
    length_b = vector_length(vector_b)
    
    # Calcul de l'angle entre les vecteurs
    dot_prod = dot_product(vector_normalize(vector_a), vector_normalize(vector_b))
    angle_rad = math.acos(max(-1, min(1, dot_prod)))  # Clamping pour éviter les erreurs d'arrondi
    angle_deg = math.degrees(angle_rad)
    
    # Affichage des informations
    pr.draw_text(f"Vecteur A: ({vector_a.x:.2f}, {vector_a.y:.2f}, {vector_a.z:.2f})", x, y, 20, pr.BLACK)
    pr.draw_text(f"Longueur A: {length_a:.2f}", x, y + 25, 20, pr.RED)
    
    pr.draw_text(f"Vecteur B: ({vector_b.x:.2f}, {vector_b.y:.2f}, {vector_b.z:.2f})", x, y + 55, 20, pr.BLACK)
    pr.draw_text(f"Longueur B: {length_b:.2f}", x, y + 80, 20, pr.GREEN)
    
    pr.draw_text(f"Angle entre A et B: {angle_deg:.1f}°", x, y + 110, 20, pr.BLUE)
    pr.draw_text(f"Aire du parallélogramme: {area:.2f}", x, y + 140, 22, pr.PURPLE)

def main():
    pr.init_window(1000, 700, "Parallélogramme 3D - Exercice 4")
    camera = initialize_camera()
    pr.set_target_fps(60)
    grid_size = 10
    movement_speed = 0.1
    
    # Définir l'origine et les deux vecteurs du parallélogramme
    origin = Vector3(0, 0, 0)
    vector_a = Vector3(3, 1, 0)    # Premier vecteur
    vector_b = Vector3(1, 2, 1)    # Deuxième vecteur
    
    # Calculer et afficher l'aire dans la console
    area = calculate_parallelogram_area(vector_a, vector_b)
    print(f"Vecteur A: ({vector_a.x}, {vector_a.y}, {vector_a.z})")
    print(f"Vecteur B: ({vector_b.x}, {vector_b.y}, {vector_b.z})")
    print(f"Aire du parallélogramme: {area:.3f} unités²")
    
    # Calcul du produit vectoriel pour information
    cross_prod = cross_product(vector_a, vector_b)
    print(f"Produit vectoriel A×B: ({cross_prod.x:.3f}, {cross_prod.y:.3f}, {cross_prod.z:.3f})")
    print(f"Norme du produit vectoriel: {vector_length(cross_prod):.3f}")

    while not pr.window_should_close():
        update_camera_position(camera, movement_speed)
        
        pr.begin_drawing()
        pr.clear_background(pr.RAYWHITE)
        
        # Mode 3D
        pr.begin_mode_3d(camera)
        
        pr.draw_grid(grid_size, 1)  # Grille de référence
        draw_parallelogram(origin, vector_a, vector_b)
        
        pr.end_mode_3d()
        
        pr.end_drawing()

    pr.close_window()

# Lancer le programme principal
if __name__ == "__main__":
    main()


