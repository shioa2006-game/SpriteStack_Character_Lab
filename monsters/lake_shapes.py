"""Parametric solids on the Lab's labelled voxel grid (+Y forward, +Z up)."""
import numpy as np

from objects.volume import Volume


class Skin(Volume):
    def oval(self, center, radii, material, part, *, lean=0, taper=0):
        x, y, z = [(axis - c) / r for axis, c, r in zip(
            (self.x, self.y, self.z), center, radii)]
        width = np.clip(1 - taper * z, .12, 1.8)
        self.paint((x / width) ** 2 + ((y - lean*z) / width) ** 2 + z*z <= 1, material, part)

    def segment(self, start, end, r0, r1, material, part, *, width=1, depth=1):
        """Rounded tapered segment, optionally elliptical across X and Z."""
        a, b = np.array(start, dtype=float), np.array(end, dtype=float)
        scale = np.array([width, 1, depth])
        axis = (b-a)/scale
        offsets = [(coord-c)/s for coord,c,s in zip((self.x,self.y,self.z), a, scale)]
        t = np.clip(sum(d*k for d,k in zip(offsets,axis)) / (axis@axis), 0, 1)
        distance = sum((d-k*t)**2 for d,k in zip(offsets,axis))
        self.paint(distance <= (r0+(r1-r0)*t)**2, material, part)

    def ribbon(self, knots, material, part, *, width=1, depth=1):
        """Smooth joined volumes along a Catmull-Rom centerline with authored thickness."""
        nodes = np.array(knots, dtype=float)
        before = nodes[0]
        for i in range(len(nodes)-1):
            a,b,c,d = nodes[[max(0,i-1),i,i+1,min(len(nodes)-1,i+2)]]
            for u in (.333333, .666667, 1.0):
                now = .5*(2*b + (-a+c)*u + (2*a-5*b+4*c-d)*u*u + (-a+3*b-3*c+d)*u**3)
                self.segment(before[:3], now[:3], before[3], now[3], material, part, width=width, depth=depth)
                before = now
