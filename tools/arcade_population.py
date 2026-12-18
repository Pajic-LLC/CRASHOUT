"""Place the fitted human-base Arcade pedestrians and their independent rigs."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Pedestrian:
    position: tuple[float, float, float]
    height: float

PEDESTRIANS = (
    Pedestrian((-3.5,.03,-2.8),.99),
    Pedestrian((3.9,.03,-6.3),1.02),
    Pedestrian((9.70,.13,-.40),1.00),
    Pedestrian((-6.55,.03,-3.75),.96),
    Pedestrian((-.8,.03,4.8),1.00),
)
PROMENADE = (
    Pedestrian((28.45,.03,-2.24),1.00),
    Pedestrian((26.04,.03,6.1),1.00),
    Pedestrian((38.20,.03,-1.66),1.00),
)

TRANSIT_PLACEMENTS = {
    4: (47.6,.03,7.4),
    6: (68.7,.03,7.1),
}


def format_number(values):
    return " ".join(f"{value:.9g}" for value in values)


def id_of(number):
    return f"c9000000-0000-4000-8000-{number:012x}"


def world_rows(east_promenade, transit=False):
    actors = PEDESTRIANS + PROMENADE if east_promenade else PEDESTRIANS
    for index, item in enumerate(actors):
        actor, part = id_of(8540+index*2),id_of(8541+index*2)
        mesh, rig = id_of(8500+index*2),id_of(8501+index*2)
        # Distinct scales and initial facing keep silhouettes from lining up.
        yaw = .12*index
        pose = format_number((0,yaw,0,(1-yaw*yaw)**.5,*([item.height]*3)))
        position = TRANSIT_PLACEMENTS.get(index,item.position) if transit else item.position
        place = format_number(position)
        yield f"resource {mesh}"
        yield f"resource {rig}"
        yield (f"entity {actor} spatial {place} 1 transform {pose} "
               f"character {1.73*item.height:.6f} .27 66 94 .872664626 .28 .40 0 0 0 0 0 0 0 "
               f"animation {rig} 0 {index*.37:.4f} 1 1 1")
        yield (f"entity {part} spatial {place} 1 rig_part {actor} 11 resource render_mesh {mesh} "
               f"resource render_material {id_of(40012)}")
