import math
import sys
from typing import List, Tuple, Optional

# =====================================================================
# 1. GYROVECTOR & HYPERBOLIC GEOMETRY MATH (Poincaré Ball Model)
# =====================================================================

class Vec3:
    __slots__ = ('x', 'y', 'z')

    def __init__(self, x: float, y: float, z: float):
        self.x = float(x)
        self.y = float(y)
        self.z = float(z)

    def norm_sq(self) -> float:
        return self.x * self.x + self.y * self.y + self.z * self.z

    def norm(self) -> float:
        return math.sqrt(self.norm_sq())

    def dot(self, other: 'Vec3') -> float:
        return self.x * other.x + self.y * other.y + self.z * other.z

    def cross(self, other: 'Vec3') -> 'Vec3':
        return Vec3(
            self.y * other.z - self.z * other.y,
            self.z * other.x - self.x * other.z,
            self.x * other.y - self.y * other.x
        )

    def __add__(self, other: 'Vec3') -> 'Vec3':
        return Vec3(self.x + other.x, self.y + other.y, self.z + other.z)

    def __sub__(self, other: 'Vec3') -> 'Vec3':
        return Vec3(self.x - other.x, self.y - other.y, self.z - other.z)

    def __mul__(self, scalar: float) -> 'Vec3':
        return Vec3(self.x * scalar, self.y * scalar, self.z * scalar)

    def __neg__(self) -> 'Vec3':
        return Vec3(-self.x, -self.y, -self.z)

    def normalized(self) -> 'Vec3':
        n = self.norm()
        return self * (1.0 / n) if n > 1e-9 else Vec3(0, 0, 0)


def mobius_add(u: Vec3, v: Vec3) -> Vec3:
    """Computes Möbius addition u (+) v in the Poincaré ball."""
    u2 = u.norm_sq()
    v2 = v.norm_sq()
    uv = u.dot(v)

    denom = 1.0 + 2.0 * uv + u2 * v2
    if abs(denom) < 1e-12:
        denom = 1e-12

    num1 = 1.0 + 2.0 * uv + v2
    num2 = 1.0 - u2

    res = (u * num1) + (v * num2)
    return res * (1.0 / denom)


def hyperbolic_distance(u: Vec3, v: Vec3) -> float:
    """Computes geodesic distance d_H(u, v) in hyperbolic space."""
    neg_u = -u
    diff = mobius_add(neg_u, v)
    r = diff.norm()
    r = min(r, 0.999999)  # Keep within unit ball bounds
    return 2.0 * math.atanh(r)


# =====================================================================
# 2. GEODESIC RAY TRACING ENGINE
# =====================================================================

class HyperbolicRay:
    """
    In Poincaré space, geodesics are circular arcs orthogonal to the boundary sphere.
    For a ray starting at p0 with initial direction v0:
    """
    def __init__(self, start: Vec3, direction: Vec3):
        self.start = start
        self.direction = direction.normalized()

    def point_at(self, t: float) -> Vec3:
        """Approximates ray tracing along the geodesic path in H^3."""
        # Incremental Möbius shift along tangent direction
        step_vec = self.direction * math.tanh(t / 2.0)
        return mobius_add(self.start, step_vec)


class HyperbolicSphere:
    """A ideal manifold object defined by hyperbolic center and radius."""
    def __init__(self, center: Vec3, radius_h: float, char: str):
        self.center = center
        self.radius_h = radius_h
        self.char = char

    def intersect(self, ray: HyperbolicRay, max_t: float = 3.0, steps: int = 40) -> Optional[float]:
        """Numerical geodesic intersection sampling."""
        dt = max_t / steps
        for i in range(steps):
            t = i * dt
            p = ray.point_at(t)
            if p.norm() >= 0.99:  # Outer boundary limit
                break
            if hyperbolic_distance(p, self.center) <= self.radius_h:
                return t
        return None


# =====================================================================
# 3. ASCII RENDERER & SIMULATION
# =====================================================================

class HyperbolicCamera:
    def __init__(self, position: Vec3, fov: float = 1.5):
        self.position = position
        self.fov = fov

    def render(self, scene: List[HyperbolicSphere], width: int = 80, height: int = 40) -> str:
        aspect = width / (height * 2.0)  # Adjust for non-square ASCII characters
        buffer = []

        for y in range(height):
            row = []
            ny = (1.0 - 2.0 * (y + 0.5) / height)
            for x in range(width):
                nx = (2.0 * (x + 0.5) / width - 1.0) * aspect * self.fov

                # Ray direction from camera plane
                ray_dir = Vec3(nx, ny, 1.0).normalized()
                ray = HyperbolicRay(self.position, ray_dir)

                # Trace scene
                hit_char = '.'
                closest_t = float('inf')

                for obj in scene:
                    t = obj.intersect(ray)
                    if t is not None and t < closest_t:
                        closest_t = t
                        # Distance shading gradient
                        shade_idx = min(int(t * 3), 3)
                        shading = ['@', '#', '*', ':']
                        hit_char = shading[shade_idx]

                row.append(hit_char)
            buffer.append(''.join(row))

        return '\n'.join(buffer)


# =====================================================================
# 4. EXECUTION DEMO
# =====================================================================

if __name__ == "__main__":
    # Create scene with objects in hyperbolic space
    scene = [
        HyperbolicSphere(center=Vec3(0.0, 0.0, 0.4), radius_h=0.5, char='A'),
        HyperbolicSphere(center=Vec3(-0.3, 0.2, 0.6), radius_h=0.3, char='B'),
        HyperbolicSphere(center=Vec3(0.3, -0.2, 0.5), radius_h=0.4, char='C'),
    ]

    # Position camera near origin of Poincaré ball
    camera = HyperbolicCamera(position=Vec3(0.0, 0.0, -0.2))

    print("--- Hyperbolic Space Render (Poincaré Ball Model) ---")
    output = camera.render(scene, width=70, height=30)
    print(output)