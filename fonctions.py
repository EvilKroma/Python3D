import pyray as pr
import math
from pyray import Vector3
import random
import numpy as np

def cross_product(A, B):
    x = A.y * B.z - A.z * B.y
    y = A.z * B.x - A.x * B.z  
    z = A.x * B.y - A.y * B.x
    return Vector3(x, y, z)

def dot_product(A, B):
    result = (A.x * B.x) + (A.y * B.y) + (A.z * B.z)
    return result

def vector_length(vector):
    return math.sqrt(dot_product(vector, vector))

def vector_normalize(vector):
    length = vector_length(vector)
    if length < 1e-6:
        return Vector3(1.0, 0.0, 0.0)
    result = Vector3((vector.x / length) , (vector.y / length) , (vector.z / length))
    return result

def scaling_matrix(axis, k):
    """Génère une matrice de mise à l'échelle le long d'un axe arbitraire."""
    axis = vector_normalize(axis)
    return np.array([
        [k if axis.x != 0 else 1, 0, 0],
        [0, k if axis.y != 0 else 1, 0],
        [0, 0, k if axis.z != 0 else 1]
    ])

def rotation_matrix(axis, theta):
    """Génère une matrice de rotation autour d'un axe arbitraire."""
    axis = vector_normalize(axis)
    cos_theta = np.cos(theta)
    sin_theta = np.sin(theta)
    
    return np.array([
        [cos_theta + axis.x**2 * (1 - cos_theta), axis.x * axis.y * (1 - cos_theta) - axis.z * sin_theta, axis.x * axis.z * (1 - cos_theta) + axis.y * sin_theta],
        [axis.y * axis.x * (1 - cos_theta) + axis.z * sin_theta, cos_theta + axis.y**2 * (1 - cos_theta), axis.y * axis.z * (1 - cos_theta) - axis.x * sin_theta],
        [axis.z * axis.x * (1 - cos_theta) - axis.y * sin_theta, axis.z * axis.y * (1 - cos_theta) + axis.x * sin_theta, cos_theta + axis.z**2 * (1 - cos_theta)]
    ])

def orthographic_projection_matrix(axis):
    """Génère une matrice de projection orthographique pour la projection sur un plan normal à un axe donné."""
    axis = vector_normalize(axis)
    nx, ny, nz = axis.x, axis.y, axis.z
    # Matrice de projection orthographique : I - n*n^T
    # où n est l'axe normalisé (normal au plan de projection)
    projection = np.array([
        [1 - nx*nx, -nx*ny, -nx*nz],
        [-ny*nx, 1 - ny*ny, -ny*nz],
        [-nz*nx, -nz*ny, 1 - nz*nz]
    ])
    return projection