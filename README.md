# Exercise 2 – Data Structures and Algorithms

Run the Python file with `europe_cities.geojson` in the same folder (needs `numpy`, `scipy`, `matplotlib`).

## Step 1 - Load the cities
All 720 cities are stored in a dictionary `{name: [lon, lat]}`.

## Step 2 - Distances
Distances are computed with the Haversine formula (`h_distance`), because the coordinates are degrees on a sphere.
For the 5 cities this gives 10 pairs, *e.g.* Amsterdam-Paris = 429.7 km, Berlin-Madrid = 1869.8 km.

## Step 3 - Sorting
| Algorithm | Time |
|---|---|
| Bubble sort | 0.032 ms |
| `sorted()` | 0.042 ms |

Both give the same result. With only few ms difference.

## Step 4 - Searching (Amsterdam in 720 names)
| Algorithm | Index | Time |
|---|---|---|
| Linear search | 291 | 0.0290 ms |
| Binary search | 24 | 0.0232 ms |

Linear search checks names one by one (292 checks). Binary search halves a sorted list each step (about 9 checks).
The indexes differ because binary search uses the sorted list.

## Step 5 - Stack vs queue
| Structure | Steps to find Amsterdam | Time |
|---|---|---|
| Stack (list, Last-In, First-Out) | 429 | 0.0653 ms |
| Queue (deque, First-In, First-Out) | 292 | 0.0544 ms |

The queue takes from the front and the stack from the back, so Amsterdam (292nd of 720) was reached faster by the queue.
Both only give access to one end, so they are not made for searching.

## Step 6 & 7 - Graph
`build_graph()` builds `{city: {other_city: distance}}` from the distances list, without typing names.
*Example:* `graph["Paris"]["Rome"]` = 1108.2 km. The graph is plotted with matplotlib.

## Step 8 - KD Tree
Cities are converted to 3D points (`to_xyz`) so straight-line distance matches real distance.
My own small KD-tree counts the checked cities, because scipy does not report that.

| City | Nearest | KD-tree | Checked | Brute force | Checked |
|---|---|---|---|---|---|
| Amsterdam | Haarlem (14.4 km) | 0.1010 ms | 21 | 0.4346 ms | 720 |
| Berlin | Potsdam (26.1 km) | 0.0354 ms | 16 | 0.3751 ms | 720 |
| Paris | Lagny-sur-Marne (30.5 km) | 0.0202 ms | 18 | 0.3579 ms | 720 |
| Madrid | Alcalá de Henares (29.6 km) | 0.0178 ms | 16 | 0.3546 ms | 720 |
| Rome | Tivoli (19.8 km) | 0.0147 ms | 16 | 0.3486 ms | 720 |

Both find the same city, but the KD tree checks only 16-21 cities instead of 720, and is about 4-24× faster.

## Lecture equations
**Schwarzschild radius**  
R = 2GM / c²: Earth = 0.0089 m, Sun = 2954.1 m.

**y = (eˣ·sin x + √(x²+1)) / ln(x+1):** \
y(0.5) = 4.7069, y(1) = 5.3402, \
y(2) = 8.1511. \
Not defined for x ≤ −1 or x = 0 \
*(ln(1) = 0 = division by zero)*.
