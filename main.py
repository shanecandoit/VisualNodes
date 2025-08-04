import random
import sys
import yaml

import pygame


class App:
    def __init__(self, width=800, height=600):
        pygame.init()
        self.screen = pygame.display.set_mode((width, height), pygame.RESIZABLE)
        pygame.display.set_caption("Pygame App")
        self.clock = pygame.time.Clock()
        self.running = True
        self.graph = None

    def run(self):
        while self.running:
            self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(60)
        pygame.quit()
        sys.exit()

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_SPACE, pygame.K_RIGHT):
                    if self.graph:
                        self.graph.step_simulation(forward=True)
                elif event.key == pygame.K_LEFT:
                    if self.graph:
                        self.graph.step_simulation(forward=False)

    def update(self):
        if self.graph:
            self.graph.update(self.screen)

    def draw(self):
        self.screen.fill((30, 30, 30))
        if self.graph:
            self.graph.draw(self.screen)
        pygame.display.flip()

# --- Node Classes ---
class Node:
    def __init__(self, name, node_type="generic", position=(0, 0), **attributes):
        self.name = name
        self.type = node_type
        self.position = position
        self.attributes = attributes
        self.inputs = []
        self.outputs = []
        self.state = {}
        self.velocity = [0.0, 0.0]

    def receive(self, atom, port=None):
        pass

    def process(self):
        pass

    def emit(self, port=None):
        pass

    def draw(self, screen, font, highlight=False):
        x, y = int(self.position[0]), int(self.position[1])
        text = font.render(self.name, True, (0,0,0))
        rect = text.get_rect(center=(x, y))
        if self.type in ("input", "output"):
            pygame.draw.circle(screen, (100,180,255), (x, y), 30)
            pygame.draw.circle(screen, (0,0,0), (x, y), 30, 2)
        else:
            node_rect = pygame.Rect(x-45, y-30, 90, 60)
            pygame.draw.rect(screen, (100,180,255), node_rect, border_radius=20)
            pygame.draw.rect(screen, (0,0,0), node_rect, 2, border_radius=20)
        screen.blit(text, rect)
        if hasattr(self, 'logic_text') and self.logic_text:
            self.draw_logic_text(screen, x, y)

    def draw_logic_text(self, screen, x, y):
        logic_font = pygame.font.SysFont(None, 20)
        logic_surf = logic_font.render(self.logic_text, True, (0,0,0))
        logic_rect = logic_surf.get_rect(midleft=(x+55, y))
        logic_bg = pygame.Rect(logic_rect.left-6, logic_rect.top-2, logic_rect.width+12, logic_rect.height+4)
        pygame.draw.rect(screen, (220,220,220), logic_bg, border_radius=8)
        pygame.draw.rect(screen, (120,120,120), logic_bg, 1, border_radius=8)
        screen.blit(logic_surf, logic_rect)

class InputNode(Node):
    def __init__(self, name, values):
        super().__init__(name, node_type="input")
        self.values = values
        self.index = 0
    def emit(self, port=None):
        if self.index < len(self.values):
            val = self.values[self.index]
            self.index += 1
            return val
        return None

class FilterNode(Node):
    def __init__(self, name, logic, logic_text):
        super().__init__(name, node_type="filter")
        self.logic = logic
        self.logic_text = logic_text
    def receive(self, atom, port=None):
        if atom is not None and self.logic(atom):
            return atom
        return None

class FilterPositiveNode(FilterNode):
    def __init__(self, name):
        super().__init__(name, logic=lambda x: x > 0, logic_text="x > 0")

class SumNode(Node):
    def __init__(self, name):
        super().__init__(name, node_type="sum")
        self.total = 0
    def receive(self, atom, port=None):
        if atom is not None:
            self.total += atom
    def emit(self, port=None):
        return self.total

class CountNode(Node):
    def __init__(self, name):
        super().__init__(name, node_type="count")
        self.count = 0
    def receive(self, atom, port=None):
        if atom is not None:
            self.count += 1
    def emit(self, port=None):
        return self.count

class AverageNode(Node):
    def __init__(self, name):
        super().__init__(name, node_type="average")
        self.sum = 0
        self.count = 0
    def receive(self, total, count):
        self.sum = total
        self.count = count
    def emit(self, port=None):
        if self.count == 0:
            return None
        return self.sum / self.count

class OutputNode(Node):
    def __init__(self, name):
        super().__init__(name, node_type="output")
    def receive(self, atom, port=None):
        self.last_value = atom
    def emit(self, port=None):
        return getattr(self, 'last_value', None)

class Graph:
    def __init__(self):
        self.nodes = {}
        self.edges = []  # List of (source, dest, attributes) tuples
        self.sim_atoms = []  # Atoms in flight: list of {'node': node_name, 'value': value, 'id': int}
        self.sim_history = []  # List of (sim_atoms, input_index, node states)
        self.sim_done = False
        self._input_index = 0
        self._atom_id_counter = 0

    def add_node(self, node):
        self.nodes[node.name] = node

    def add_edge(self, source, dest, **attributes):
        self.edges.append((source, dest, attributes))

    def get_node(self, name):
        return self.nodes.get(name)

    def remove_node(self, name):
        if name in self.nodes:
            del self.nodes[name]
            self.edges = [e for e in self.edges if e[0] != name and e[1] != name]

    def remove_edge(self, source, dest):
        self.edges = [e for e in self.edges if not (e[0] == source and e[1] == dest)]

    def save_to_yaml(self, filename):
        data = {
            'nodes': [
                {
                    'name': n.name,
                    'type': n.type,
                    'position': {'x': int(n.position[0]), 'y': int(n.position[1])},
                    'attributes': n.attributes
                } for n in self.nodes.values()
            ],
            'edges': [
                {
                    'source': e[0],
                    'dest': e[1],
                    'attributes': e[2]
                } for e in self.edges
            ]
        }
        with open(filename, 'w') as f:
            yaml.dump(data, f)

    def load_from_yaml(self, filename):
        with open(filename, 'r') as f:
            data = yaml.safe_load(f)
        self.nodes = {}
        for n in data.get('nodes', []):
            pos = n.get('position', {'x': 0, 'y': 0})
            node = Node(
                name=n['name'],
                node_type=n.get('type', 'generic'),
                position=(int(pos.get('x', 0)), int(pos.get('y', 0))),
                **n.get('attributes', {})
            )
            self.add_node(node)
        self.edges = []
        for e in data.get('edges', []):
            self.add_edge(e['source'], e['dest'], **e.get('attributes', {}))

    def update(self, screen):
        # Handles layout (and could handle simulation in future)
        self.layout_graph(screen)

    def draw(self, screen):
        self.draw_graph(screen)

    def step_simulation_forward(self):
        if self.sim_done:
            return
        # Save current state for undo
        self.sim_history.append(([(a.copy() if isinstance(a, dict) else dict(a)) for a in self.sim_atoms], self._input_index, self._get_node_states()))
        # If no atoms in flight, emit from input node
        if not self.sim_atoms:
            input_node = next((n for n in self.nodes.values() if n.type == "input"), None)
            if input_node and self._input_index < len(input_node.values):
                val = input_node.values[self._input_index]
                self._input_index += 1
                self._atom_id_counter += 1
                # Find first edge from input
                for e in self.edges:
                    if e[0] == input_node.name:
                        self.sim_atoms.append({'node': e[1], 'value': val, 'id': self._atom_id_counter})
                        break
            else:
                self.sim_done = True
            return
        # Move all atoms in flight to their next node
        new_atoms = []
        for atom in self.sim_atoms:
            node_name, val, atom_id = atom['node'], atom['value'], atom['id']
            node = self.nodes[node_name]
            result = node.receive(val)
            out_edges = [e for e in self.edges if e[0] == node_name]
            if out_edges:
                for e in out_edges:
                    if node.type.startswith("filter"):
                        if result is not None:
                            new_atoms.append({'node': e[1], 'value': result, 'id': atom_id})
                    else:
                        if result is not None:
                            new_atoms.append({'node': e[1], 'value': result, 'id': atom_id})
            if node.type == "output":
                node.receive(val)
        self.sim_atoms = new_atoms
        if not self.sim_atoms and self._input_index >= len(self.nodes['input'].values):
            self.sim_done = True

    def step_simulation_backward(self):
        if not self.sim_history:
            return
        prev_atoms, prev_input_index, prev_node_states = self.sim_history.pop()
        self.sim_atoms = [a.copy() if isinstance(a, dict) else dict(a) for a in prev_atoms]
        self._input_index = prev_input_index
        self._set_node_states(prev_node_states)
        self.sim_done = False

    def _get_node_states(self):
        # Save node-specific state for undo
        return {name: node.__dict__.copy() for name, node in self.nodes.items()}

    def _set_node_states(self, state):
        for name, node_state in state.items():
            if name in self.nodes:
                self.nodes[name].__dict__.update(node_state)

    def step_simulation(self, forward=True):
        if forward:
            self.step_simulation_forward()
        else:
            self.step_simulation_backward()

    def layout_graph(self, screen):
        # Simple force-directed layout with higher friction and gutters
        k = 100  # Ideal edge length
        repulsion = 10000  # Repulsion constant
        friction = 0.4  # Increased friction for faster settling
        gutter = 80
        node_half_height = 30  # For both circle and rounded rect
        width, height = screen.get_size()
        for n1 in self.nodes.values():
            if not hasattr(n1, 'velocity'):
                n1.velocity = [0.0, 0.0]
            fx, fy = 0, 0
            for n2 in self.nodes.values():
                if n1 is n2:
                    continue
                dx = n1.position[0] - n2.position[0]
                dy = n1.position[1] - n2.position[1]
                dist_sq = dx*dx + dy*dy + 0.01
                force = repulsion / dist_sq
                fx += dx * force
                fy += dy * force
            for e in self.edges:
                if e[0] == n1.name:
                    n2 = self.nodes[e[1]]
                elif e[1] == n1.name:
                    n2 = self.nodes[e[0]]
                else:
                    continue
                dx = n2.position[0] - n1.position[0]
                dy = n2.position[1] - n1.position[1]
                dist = max((dx*dx + dy*dy) ** 0.5, 1)
                force = (dist - k) * 0.1
                fx += dx / dist * force
                fy += dy / dist * force
            # Update velocity and position with friction
            n1.velocity[0] = (n1.velocity[0] + fx * 0.01) * friction
            n1.velocity[1] = (n1.velocity[1] + fy * 0.01) * friction
            x = min(max(n1.position[0] + n1.velocity[0], 50), width-50)
            # Prevent nodes (except input) from going above gutter + node_half_height
            if getattr(n1, 'type', None) == 'input':
                y = gutter
            elif getattr(n1, 'type', None) == 'output':
                y = height - gutter
            else:
                min_y = gutter + node_half_height
                max_y = height - gutter
                y = min(max(n1.position[1] + n1.velocity[1], min_y), max_y)
            n1.position = (x, y)
        # Pin input/output
        input_node = None
        output_node = None
        for node in self.nodes.values():
            if getattr(node, 'type', None) == 'input':
                input_node = node
            if getattr(node, 'type', None) == 'output':
                output_node = node
        if input_node:
            input_node.position = (width // 2, gutter)
            input_node.velocity = [0.0, 0.0]
        if output_node:
            output_node.position = (width // 2, height - gutter)
            output_node.velocity = [0.0, 0.0]

    def draw_graph(self, screen):
        # Draw edges
        for e in self.edges:
            n1 = self.nodes[e[0]]
            n2 = self.nodes[e[1]]
            pygame.draw.line(screen, (200,200,200), n1.position, n2.position, 2)
        # Draw gutter line below input node
        width, height = screen.get_size()
        gutter = 80
        pygame.draw.line(screen, (100, 100, 100), (0, gutter + 30), (width, gutter + 30), 1)
        # Draw Atoms in flight as green circles at their node positions
        for atom in self.sim_atoms:
            node = self.nodes.get(atom['node'])
            if node:
                x, y = int(node.position[0]), int(node.position[1])
                pygame.draw.circle(screen, (0, 220, 80), (x, y), 16)
                font = pygame.font.SysFont(None, 20)
                text = font.render(str(atom['value']), True, (255,255,255))
                rect = text.get_rect(center=(x, y))
                screen.blit(text, rect)
        # Draw input atoms still queued in the input node
        input_node = self.nodes.get('input')
        if input_node:
            x, y = int(input_node.position[0]), int(input_node.position[1])
            spacing = 36
            for i in range(self._input_index, len(input_node.values)):
                offset = (i - self._input_index)
                atom_x = x - (spacing * (len(input_node.values)-self._input_index-1)/2) + offset * spacing
                atom_y = y - 40  # stack above input node
                pygame.draw.circle(screen, (0, 220, 80), (int(atom_x), int(atom_y)), 16)
                font = pygame.font.SysFont(None, 20)
                text = font.render(str(input_node.values[i]), True, (255,255,255))
                rect = text.get_rect(center=(int(atom_x), int(atom_y)))
                screen.blit(text, rect)
        # Draw nodes
        font = pygame.font.SysFont(None, 24)
        mouse_pos = pygame.mouse.get_pos()
        hovered_node = None
        for node in self.nodes.values():
            x, y = int(node.position[0]), int(node.position[1])
            if node.type in ("input", "output"):
                dist = ((mouse_pos[0] - x) ** 2 + (mouse_pos[1] - y) ** 2) ** 0.5
                if dist <= 30:
                    hovered_node = node
            else:
                node_rect = pygame.Rect(x-45, y-30, 90, 60)
                if node_rect.collidepoint(mouse_pos):
                    hovered_node = node
            node.draw(screen, font)
        # Draw debug info for hovered node
        if hovered_node:
            width, height = screen.get_size()
            debug_font = pygame.font.SysFont(None, 22)
            debug_text = f"type: {hovered_node.type}  name: {hovered_node.name}  x: {int(hovered_node.position[0])}  y: {int(hovered_node.position[1])}"
            debug_surf = debug_font.render(debug_text, True, (255,255,255))
            debug_bg = pygame.Rect(0, height-32, width, 32)
            pygame.draw.rect(screen, (40,40,40), debug_bg)
            screen.blit(debug_surf, (16, height-28))

if __name__ == "__main__":
    app = App()
    # Build the graph
    g = Graph()
    input_node = InputNode("input", [1, -2, 3, 4, -5])
    filter_node = FilterPositiveNode("filter")
    sum_node = SumNode("sum")
    count_node = CountNode("count")
    avg_node = AverageNode("average")
    output_node = OutputNode("output")
    g.add_node(input_node)
    g.add_node(filter_node)
    g.add_node(sum_node)
    g.add_node(count_node)
    g.add_node(avg_node)
    g.add_node(output_node)
    g.add_edge("input", "filter")
    g.add_edge("filter", "sum")
    g.add_edge("filter", "count")
    g.add_edge("sum", "average")
    g.add_edge("count", "average")
    g.add_edge("average", "output")
    # Initialize node positions randomly
    for i, node in enumerate(g.nodes.values()):
        node.position = (random.randint(100, 700), random.randint(100, 500))
    app.graph = g
    app.run()
