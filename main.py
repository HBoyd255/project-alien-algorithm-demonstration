import cv2
import numpy

from modules.video import Video

vid = Video(local=True)

MAZE_HEIGHT = 40
MAZE_WIDTH = 40


neighbors = numpy.array(
    (
        (1, 0),
        (1, 1),
        (0, 1),
        (-1, 1),
        (-1, 0),
        (-1, -1),
        (0, -1),
        (1, -1),
    )
)

# An array, then once solved, will hold the distance from each point, to the goal.
# Each point currently set to 999 as the distances are unknown.
maze_point_distances = numpy.full((MAZE_HEIGHT, MAZE_WIDTH), 9999)

off_limits = numpy.zeros((MAZE_HEIGHT, MAZE_WIDTH), dtype=bool)

for i in range(7):
    off_limits[5, i] = 1


def valid_outer_point(outer_point):

    if outer_point[0] < 0:
        return 0

    if outer_point[0] >= MAZE_HEIGHT:
        return 0

    if outer_point[1] < 0:
        return 0

    if outer_point[1] >= MAZE_WIDTH:
        return 0

    if off_limits[outer_point]:
        return 0

    return 1


# Flood fill works by starting at the target point on a map, the exploring outwards


# start_point = (8, 8)
end_point = (12, 3)  # Y X


# List to hold all the pending points
points_to_explore = []
from collections import deque

points_to_explore = deque()

# The goal is0 units from the goal.
maze_point_distances[end_point] = 0

points_to_explore.append(end_point)

loops = 0

while points_to_explore:

    print(loops)
    loops += 1

    # Get the inner point, the current point that is being operated on, as
    # opposed to the outer point, which refers to one of the 8 points
    # surrounding the inner point.
    inner_point = points_to_explore.popleft()

    for direction_i in range(8):

        outer_point = tuple(inner_point + neighbors[direction_i])

        if not valid_outer_point(outer_point):
            continue

        # If the direction index is even, then the inner and outer points are
        # orthogonal, and have a distance of 2. If the direction index is odd, they
        # are diagonal and have a distance of 3.
        if direction_i & 1:
            distance_to_outer_point = 3
        else:
            distance_to_outer_point = 2

        inner_distance = maze_point_distances[inner_point]
        existing_outer_distance = maze_point_distances[outer_point]
        new_outer_distance = inner_distance + distance_to_outer_point

        if new_outer_distance < existing_outer_distance:

            # print("UPDATE", end="")
            # print("NEW " + str(new_outer_distance), end="")
            # print("OLD " + str(existing_outer_distance))
            maze_point_distances[outer_point] = new_outer_distance
            points_to_explore.append(outer_point)

    image = numpy.zeros((MAZE_HEIGHT, MAZE_WIDTH, 3), numpy.uint8)

    for y in range(maze_point_distances.shape[0]):
        for x in range(maze_point_distances.shape[1]):

            if inner_point == (y, x):
                image[(y, x)] = (0, 255, 0)
                continue

            val = maze_point_distances[y, x]

            if val == 9999:
                image[(y, x)] = (0, 0, 255)
                continue

            if val > 255:
                val = 255

            val = 255 - val

            image[(y, x)] = (val, val, val)

    large_image = cv2.resize(
        image,
        (MAZE_WIDTH * 5, MAZE_HEIGHT * 5),
        interpolation=cv2.INTER_NEAREST,
    )

    vid.show("image", large_image)
