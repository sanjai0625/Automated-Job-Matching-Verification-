def calculate_total_distance(routes_str, path_str):
    # Parse routes
    routes = routes_str.split(',')
    graph = {}
    for route in routes:
        route = route.strip()
        from_town = route[0]
        to_town = route[1]
        dist = int(route[2:])
        graph[(from_town, to_town)] = dist

    # Parse path
    path = path_str.split('-')

    total = 0
    for i in range(len(path) - 1):
        key = (path[i], path[i + 1])
        if key not in graph:
            return "no route exist"
        total += graph[key]

    return total

# Example usage
routes_input = "ab5,bc4,cd4,de6"
path_input = "a-b-c-d"
result = calculate_total_distance(routes_input, path_input)
print(result)