import pyray as pr
import numpy as np
from pyray import Vector3

from Exercice_1 import (
    initialize_camera,
    update_camera_position,
    load_ply_file,
    initialize_mesh_for_transforming,
    apply_transformations_homogeneous,
    draw_mesh,
    rotation_matrix_homogeneous,
    rotation_matrix_homogeneous,
    translation_matrix,
    orthographic_projection_matrix_homogeneous,
    perspective_projection_matrix
)
import math

def draw_simple_plane(y_level, size=10, spacing=1):
    """Dessine une grille plane à une hauteur y_level."""
    color = pr.LIGHTGRAY
    # Lignes parallèles à X
    for z in range(-size, size + 1, spacing):
        start = Vector3(-size, y_level, z)
        end = Vector3(size, y_level, z)
        pr.draw_line_3d(start, end, color)
    # Lignes parallèles à Z
    for x in range(-size, size + 1, spacing):
        start = Vector3(x, y_level, -size)
        end = Vector3(x, y_level, size)
        pr.draw_line_3d(start, end, color)

def draw_mesh_color(mesh, color):
    """Dessine le mesh avec une couleur spécifique."""
    for face in mesh.faces:
        v0 = Vector3(*mesh.vertices[face[0]])
        v1 = Vector3(*mesh.vertices[face[1]])
        v2 = Vector3(*mesh.vertices[face[2]])
        pr.draw_triangle_3d(v0, v1, v2, color)
    # On ne dessine pas les arêtes pour l'ombre pour un effet plus propre

def main():
    pr.init_window(1000, 900, "Cube central tournant avec cubes orbitaux")
    pr.set_target_fps(60)

    # Charger l'objet central
    mesh_file = "cube.ply"  # Remplacez par le chemin réel vers votre fichier PLY
    mesh = load_ply_file(mesh_file)
    initialize_mesh_for_transforming(mesh)

    # Contrôles GUI
    translate_x_ptr = pr.ffi.new('float *', 0.0)
    translate_y_ptr = pr.ffi.new('float *', 0.0)
    translate_z_ptr = pr.ffi.new('float *', 0.0)
    rotation_angle_ptr = pr.ffi.new('float *', 0.0)
    axis_x_ptr = pr.ffi.new('float *', 1.0)
    axis_y_ptr = pr.ffi.new('float *', 0.0)
    axis_z_ptr = pr.ffi.new('float *', 0.0)
    orbit_count_ptr = pr.ffi.new('float *', 5)
    orbit_radius_ptr = pr.ffi.new('float *', 5)
    
    # Paramètres du plan de projection (sol)
    plane_y = -5.0

    # Créer une liste de cubes orbitaux

    # Explication des paramètres :
    # - transform : Matrice de transformation courante du cube (identité au départ)
    # - angle_offset : Angle de départ aléatoire pour que les cubes ne soient pas alignés
    # - inclination : Angle d'inclinaison de l'orbite (pour ne pas qu'ils tournent tous sur un plan plat)
    # - rotation_axis : Axe autour duquel le cube tourne sur lui-même (spin)
    # - clockwise : Sens de rotation de l'orbite sur le cercle
    max_orbits = 50
    orbit_cubes = []
    for _ in range(max_orbits):
        # Générer un vecteur aléatoire sûr
        while True:
            rx = np.random.uniform(-1, 1)
            ry = np.random.uniform(-1, 1)
            rz = np.random.uniform(-1, 1)
            if rx*rx + ry*ry + rz*rz > 0.01:
                break
        
        orbit_cubes.append({
            "transform": np.eye(4),
            "angle_offset": float(np.random.uniform(0, 2 * np.pi)),
            "inclination": float(np.random.uniform(-np.pi / 4, np.pi / 4)),
            "rotation_axis": Vector3(float(rx), float(ry), float(rz)),
            "clockwise": np.random.choice([True, False]),  # Rotation aléatoire (horaire ou antihoraire)
            "scale": float(np.random.uniform(0.2, 0.8)),   # Taille aléatoire
            "radius_factor": float(np.random.uniform(0.5, 2.5)) # Facteur de rayon aléatoire
        })

    camera = initialize_camera()

    while not pr.window_should_close():
        update_camera_position(camera, movement_speed = 0.1)
        pr.begin_drawing()
        pr.clear_background(pr.RAYWHITE)  

        pr.begin_mode_3d(camera)
        
        # Dessiner le sol
        draw_simple_plane(plane_y, size=20, spacing=2)

        # Matrice d'ombre en perspective (Shadow Matrix)
        # Source de lumière ponctuelle
        light_pos = Vector3(0, 20, 0)
        dist_light_plane = light_pos.y - plane_y  # Distance entre lumière et sol (20 - (-5) = 25)

        # 1. On déplace le monde pour que la lumière soit à l'origine (0, 0, 0)
        m_to_origin = translation_matrix(-light_pos.x, -light_pos.y, -light_pos.z)

        # 2. On effectue une rotation pour aligner l'axe Y (vertical) avec l'axe Z (profondeur)
        #    Car notre matrice de perspective projette sur un plan Z=d
        #    Rotation de -90 degrés (-pi/2) autour de X : Y devient Z
        m_rotate = rotation_matrix_homogeneous(Vector3(1, 0, 0), -math.pi/2)

        # 3. Projection en perspective sur le plan z = dist_light_plane
        m_project = perspective_projection_matrix(dist_light_plane)

        # 4. On annule la rotation
        m_rotate_back = rotation_matrix_homogeneous(Vector3(1, 0, 0), math.pi/2)

        # 5. On replace la lumière à sa position d'origine
        m_back_to_pos = translation_matrix(light_pos.x, light_pos.y, light_pos.z)

        # Transformation complète : T_back @ R_back @ P @ R @ T_origin
        shadow_matrix = m_back_to_pos @ m_rotate_back @ m_project @ m_rotate @ m_to_origin

        # Transformation du cube central
        # Transformation du cube central
        # Construction de la matrice : On applique d'abord la rotation sur le cube lui-même,
        # puis on le déplace (Translation @ Rotation).
        central_translation = translation_matrix(translate_x_ptr[0], translate_y_ptr[0], translate_z_ptr[0])
        rotation_axis = Vector3(axis_x_ptr[0], axis_y_ptr[0], axis_z_ptr[0])
        central_rotation = rotation_matrix_homogeneous(rotation_axis, np.radians(rotation_angle_ptr[0]))
        
        central_transform = central_translation @ central_rotation


        # Dessiner le cube central normal
        apply_transformations_homogeneous(mesh, central_transform, np.eye(4), np.eye(4), np.eye(4))
        draw_mesh(mesh)
        
        # Dessiner l'ombre du cube central
        shadow_transform_central = shadow_matrix @ central_transform
        apply_transformations_homogeneous(mesh, shadow_transform_central, np.eye(4), np.eye(4), np.eye(4))
        draw_mesh_color(mesh, pr.GRAY)

        # Dessiner les cubes orbitaux
        for i in range(round(orbit_count_ptr[0])):
            orbit = orbit_cubes[i]
            orbit = orbit_cubes[i]
            # Calcul de l'angle courant en fonction du temps.
            # pr.get_time() retourne le temps écoulé depuis le lancement.
            # On multiplie par 1 ou -1 pour le sens, et on ajoute l'offset pour la position initiale.
            angle = pr.get_time() * (1 if orbit["clockwise"] else -1) + orbit["angle_offset"]

            # Rotation autour de l'axe du cube
            orbit_rotation = rotation_matrix_homogeneous(orbit["rotation_axis"], angle)

            # Transformation du cube orbital relative au cube central
            """ Le mouvement se déroule principalement dans le plan xz, tandis 
            que la coordonnée y introduit une inclinaison pour donner l'impression 
            que l'orbite est inclinée dans l'espace 3D."""
            
            # Position sur l'orbite (cercle incliné)
            # On multiplie le rayon global (slider) par le facteur unique de ce cube
            radius = orbit_radius_ptr[0] * orbit["radius_factor"]
            
            # Orbite de base dans le plan XZ
            orbit_x = radius * np.cos(angle)
            orbit_z = radius * np.sin(angle)
            # Inclinaison simple : on monte/descend en fonction de la position sur l'orbite
            orbit_y = radius * np.sin(angle) * np.sin(orbit["inclination"])

            orbit_translation = translation_matrix(orbit_x, orbit_y, orbit_z)
            
            # Matrice de mise à l'échelle uniforme
            s = orbit["scale"]
            orbit_scale = np.diag([s, s, s, 1])

            # Combinaison : Scale -> Rotate -> Translate -> Parent Transform
            # Ordre (droite à gauche) : Parent @ Translation @ Rotation @ Scale
            orbit_transform = central_transform @ orbit_translation @ orbit_rotation @ orbit_scale
            
            # Dessin du cube orbital
            apply_transformations_homogeneous(mesh, orbit_transform, np.eye(4), np.eye(4), np.eye(4))
            draw_mesh(mesh)
            
            # Dessin de l'ombre du cube orbital
            shadow_transform_orbit = shadow_matrix @ orbit_transform
            apply_transformations_homogeneous(mesh, shadow_transform_orbit, np.eye(4), np.eye(4), np.eye(4))
            draw_mesh_color(mesh, pr.GRAY)

        pr.end_mode_3d()

        # Contrôles GUI
        pr.draw_text("Contrôles du Cube Central", 10, 10, 20, pr.BLACK)
        pr.draw_text("Translation X:", 10, 40, 20, pr.BLACK)
        pr.gui_slider_bar(pr.Rectangle(10, 60, 200, 20), "-5.0", "5.0", translate_x_ptr, -5.0, 5.0)
        pr.draw_text("Translation Y:", 10, 90, 20, pr.BLACK)
        pr.gui_slider_bar(pr.Rectangle(10, 110, 200, 20), "-5.0", "5.0", translate_y_ptr, -5.0, 5.0)
        pr.draw_text("Translation Z:", 10, 140, 20, pr.BLACK)
        pr.gui_slider_bar(pr.Rectangle(10, 160, 200, 20), "-5.0", "5.0", translate_z_ptr, -5.0, 5.0)
        pr.draw_text("Axe de Rotation X:", 10, 190, 20, pr.BLACK)
        pr.gui_slider_bar(pr.Rectangle(10, 210, 200, 20), "-1.0", "1.0", axis_x_ptr, -1.0, 1.0)
        pr.draw_text("Axe de Rotation Y:", 10, 240, 20, pr.BLACK)
        pr.gui_slider_bar(pr.Rectangle(10, 260, 200, 20), "-1.0", "1.0", axis_y_ptr, -1.0, 1.0)
        pr.draw_text("Axe de Rotation Z:", 10, 290, 20, pr.BLACK)
        pr.gui_slider_bar(pr.Rectangle(10, 310, 200, 20), "-1.0", "1.0", axis_z_ptr, -1.0, 1.0)
        pr.draw_text("Angle de Rotation:", 10, 340, 20, pr.BLACK)
        pr.gui_slider_bar(pr.Rectangle(10, 360, 200, 20), "0", "360", rotation_angle_ptr, 0.0, 360.0)
        pr.draw_text("Cubes Orbitaux:", 10, 400, 20, pr.BLACK)
        pr.gui_slider_bar(pr.Rectangle(10, 420, 200, 20), "0", "50", orbit_count_ptr, 0, max_orbits)
        pr.draw_text("Rayon d'Orbite:", 10, 440, 20, pr.BLACK)
        pr.gui_slider_bar(pr.Rectangle(10, 460, 200, 20), "0", "10", orbit_radius_ptr, 0, 10)

        pr.end_drawing()

    pr.close_window()

if __name__ == "__main__":
    main()
