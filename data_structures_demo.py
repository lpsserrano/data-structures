import json
import math
import time
import matplotlib.pyplot as plt
from collections import deque
import numpy as np
from scipy.spatial import KDTree

#STEP 1: load cities and store into a dictionary
with open("europe_cities.geojson", "r", encoding="utf-8") as file:
    data = json.load(file)

cities = {}
for feature in data["features"]:
    name = feature["properties"]["UC_NM_MN"]
    cities[name] = feature["geometry"]["coordinates"]

#print(cities)

#STEP 2: def function and calculate distance (haversine formula)
def h_distance(p1, p2): #haversine distance in km
    lon1, lat1, lon2, lat2 = map(math.radians, [p1[0], p1[1], p2[0], p2[1]])
    a = math.sin((lat2 - lat1) / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2) ** 2

    return 2 * 6371 * math.asin(math.sqrt(a)) #earth radius in km = 6371

#print(h_distance(cities["Berlin"], cities["Madrid"]))

selected = ["Amsterdam", "Berlin", "Paris", "Madrid", "Rome"]

distances = []
for i in range(len(selected)):
    for j in range(i + 1, len(selected)):
        a, b = selected[i], selected[j]
        distances.append((a, b, h_distance(cities[a], cities[b])))

#print(distances)

#STEP 3: sort distances with two algorithms, compare time
def bubble_sort(d_list):
    d_list = d_list.copy()
    n = len(d_list)
    for i in range(n):
        for j in range(n - i - 1):
            if d_list[j][2] > d_list[j + 1][2]:
                d_list[j], d_list[j + 1] = d_list[j + 1], d_list[j]
    return d_list

start = time.perf_counter()
sorted_bubble = bubble_sort(distances)
t_bubble = (time.perf_counter() - start) * 1000 #in seconds -> milliseconds

start = time.perf_counter()
sorted_python = sorted(distances, key=lambda x: x[2])
t_python = (time.perf_counter() - start) * 1000

print(f"Bubble sort: {t_bubble:.3f} ms")
print(f"sorted(): {t_python:.3f} ms")

#STEP 4: search cities with two algorithms, compare time
names = list(cities)
sorted_names = sorted(names)

def linear_search(n_list, target):
    for i in range(len(n_list)):
        if n_list[i] == target:
            return i
    return -1
def binary_search(n_list, target):
    low, high = 0, len(n_list) - 1
    while low <= high:
        mid = (low + high) // 2
        if n_list[mid] == target:
            return mid
        elif n_list[mid] < target:
            low = mid + 1
        else:
            high = mid - 1
    return -1

target = "Amsterdam"

start = time.perf_counter()
i_linear = linear_search(names, target)
t_linear = (time.perf_counter() - start) * 1000

start = time.perf_counter()
i_binary = binary_search(sorted_names, target)
t_binary = (time.perf_counter() - start) * 1000

#Amsterdam
print(f"Linear search: index {i_linear}, {t_linear:.4f} ms")
print(f"Binary search: index {i_binary}, {t_binary:.4f} ms")

#STEP 5: test using queue and stack
stack = []
for name in names:
    stack.append(name)

queue = deque()
for name in names:
    queue.append(name)

start = time.perf_counter()
s_steps = 0
while stack:
    s_steps += 1
    if stack.pop() == target:
        break
t_stack = (time.perf_counter() - start) * 1000

start = time.perf_counter()
q_steps = 0
while queue:
    q_steps += 1
    if queue.popleft() == target:
        break
t_queue = (time.perf_counter() - start) * 1000

print(f"Stack: found after {s_steps} pops, {t_stack:.4f} ms")
print(f"Queue: found after {q_steps} dequeues, {t_queue:.4f} ms")

#STEP 6: graph
def build_graph(dist_list):
    graph = {}
    for a, b, d in dist_list:
        if a not in graph:
            graph[a] = {}
        if b not in graph:
            graph[b] = {}
        graph[a][b] = round(d, 1)
        graph[b][a] = round(d, 1)
    return graph

graph = build_graph(distances)

for city in graph:
    print(city, graph[city])

#STEP 7: visual graph
plt.figure(figsize=(8, 7))

for a in graph:
    for b in graph[a]:
       if a < b:
           x = [cities[a][0], cities[b][0]]
           y = [cities[a][1], cities[b][1]]
           plt.plot(x, y, color="gray", linewidth=0.5)
           plt.text(sum(x) / 2, sum(y) / 2, f"{graph[a][b]:.0f} km", fontsize=8)

for city in graph:
    lon, lat = cities[city]
    plt.scatter(lon, lat, color="blue", zorder=2)
    plt.text(lon + 0.3, lat + 0.3, city, fontweight="bold")


#STEP 8: KDTree
def to_xyz(lon, lat):
    lon, lat = math.radians(lon), math.radians(lat)
    return [math.cos(lat) * math.cos(lon), math.cos(lat) * math.sin(lon), math.sin(lat)]

points = np.array([to_xyz(*cities[n]) for n in names])
tree = KDTree(points)

def build_kd(idx_list, depth=0):
    if not idx_list:
        return None
    axis = depth % 3
    idx_list.sort(key=lambda i: points[i][axis])
    mid = len(idx_list) // 2
    return {"i": idx_list[mid], "axis": axis,
            "left": build_kd(idx_list[:mid], depth + 1),
            "right": build_kd(idx_list[mid + 1:], depth + 1)}

def nearest_counted(node, q, skip, best):
    if node is None:
        return
    best["checked"] += 1
    i = node["i"]
    if i != skip:
        d = math.dist(q, points[i])
        if d < best["d"]:
            best["d"], best["i"] = d, i
    diff = q[node["axis"]] - points[i][node["axis"]]
    near, far = (node["left"], node["right"]) if diff < 0 else (node["right"], node["left"])
    nearest_counted(near, q, skip, best)
    if abs(diff) < best["d"]:
        nearest_counted(far, q, skip, best)

my_tree = build_kd(list(range(len(names))))

for city in ["Amsterdam", "Berlin", "Paris", "Madrid", "Rome"]:
    q = to_xyz(*cities[city])
    start = time.perf_counter()
    dist, idx = tree.query(q, k=2) #closest point is the city itself
    t_tree = (time.perf_counter() - start) * 1000
    nearest = names[idx[1]]

    best = {"d": float("inf"), "i": None, "checked": 0}
    nearest_counted(my_tree, q, names.index(city), best)

    start = time.perf_counter()
    brute = min((o for o in names if o != city), key=lambda o: h_distance(cities[city], cities[o]))
    t_brute = (time.perf_counter() - start) * 1000

    km = h_distance(cities[city], cities[nearest])
    print(city)
    print(f"  Nearest city:  {nearest} ({km:.1f} km)")
    print(f"  KD-tree:       {t_tree:.4f} ms, checked {best['checked']} cities")
    print(f"  Brute force:   {brute}, {t_brute:.4f} ms, checked {len(names)} cities")
    print()

plt.xlabel("Longitude")
plt.ylabel("Latitude")
plt.title("Graph of the Selected Cities (distances in km)")
plt.show()