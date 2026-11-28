"""Axis-aligned boards, beams and masonry in the guild's half-unit material grid."""
from objects.volume import Volume


class Joinery(Volume):
    def box(self, x0, x1, y0, y1, z0, z1, color, part):
        mask = ((self.x >= x0) & (self.x < x1) & (self.y >= y0) &
                (self.y < y1) & (self.z >= z0) & (self.z < z1))
        self.paint(mask, color, part)
        return mask
