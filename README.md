
# Visual Dataflow Programming System

This document outlines a visual dataflow programming system designed for building and debugging programs through a graphical interface. Users define programs by connecting processing nodes, with data represented as "marbles" flowing between them. The system emphasizes clear visualization, interactive debugging, and a puzzle-like problem-solving approach.

---

## Core Concepts

* **Atoms**: Fundamental data units (characters, integers, floats, strings, booleans, errors) that flow through the system. Visually, these are represented as "marbles" with distinct colors or shapes based on their type.
* **Nodes**: Processing units that receive, manipulate, and emit atoms. Each node performs a specific operation (e.g., addition, filtering, parsing). Nodes are depicted as distinct shapes (e.g., rectangles, circles) with labels indicating their function.
* **Edges**: Connections between nodes, defining the path of atom flow. Edges are drawn as lines with arrows indicating direction. Conditional edges (e.g., "if value > 0") display their logic.
* **Graph**: The complete network of nodes and edges, representing a program.

---

## Language Specification (Textual)

The system supports a textual representation of graphs, compatible with Graphviz Dot-like syntax. This allows for program definition outside the visual editor.

### Node Declaration

`NodeName [attribute="value", ...]`

* **Example**: `Adder [type="math", operation="add"]`

### Edge Declaration

`SourceNode -> DestinationNode [condition="expression"]`

* **Example**: `Input -> Adder`
* **Example**: `CheckValue -> PositiveOutput [condition="value > 0"]`
* **Example**: `CheckValue -> NegativeOutput [condition="else"]`

### File Format

Node positions and attributes are stored in a standard format like JSON or YAML for easy loading and saving.

---

## Visual Interface (Pygame-based)

The interactive graphical interface built with Pygame provides a direct manipulation environment for program construction and debugging.

### Visual Elements

* **Nodes**: Rendered as distinct shapes with labels. Ports on nodes indicate input and output points. Nodes change appearance (e.g., color) to show active states or errors.
* **Edges**: Drawn lines with arrows. Different line styles or colors may distinguish conditional paths. Edge labels display conditional logic.
* **Atoms**: Animated "marbles" that travel along edges, showing the flow of data. Their color or shape indicates the atom's data type. Optionally, a small text overlay on the marble shows its current value.

### Interactive Features

* **Node Manipulation**:
    * **Dragging**: Click and drag nodes to rearrange the graph layout.
    * **Adding/Deleting**: UI elements or context menus allow users to create and remove nodes.
    * **Editing Properties**: A dedicated panel or pop-up allows users to modify node-specific parameters (e.g., the value for a "Constant" node, the condition for a "Filter" node).
* **Edge Manipulation**:
    * **Connecting**: Click and drag from an output port to an input port to form an edge.
    * **Deleting**: Select an edge and use a hotkey or context menu to remove it.
    * **Editing Conditions**: A dedicated interface for defining `if`/`else` logic on conditional edges.
* **Simulation Control**:
    * **Play/Pause/Stop**: Standard controls to manage the atom flow simulation.
    * **Speed Adjustment**: A slider or buttons to control the animation speed of atoms.
    * **Reset**: Clears all atoms from the graph and resets nodes to their initial state.

---

## Debugging and Problem Solving (Puzzle Mode)

The system supports a unique debugging and problem-solving paradigm.

### Problem Definition (Puzzles)

Users define "puzzles" by specifying an **Input** stream and an **Expected Output** stream. The goal is to construct a program graph that transforms the Input into the Expected Output.

* **Example**:
    * **Input**: `1,2,3,4,5` (CSV stream)
    * **Expected Output**: `[{"value": 2}, {"value": 4}]` (JSON array of even numbers)

### Time Travel Debugging

This feature is crucial for understanding program execution and identifying issues.

* **Forward Step**: Advance the simulation one logical step at a time. This could mean one atom moving, one node processing, or a user-defined quantum of execution.
* **Backward Step**: Revert the simulation one logical step at a time. This "rewinds" atom movements and node state changes, allowing users to trace errors back to their origin without restarting the entire simulation.
* **Visual History**: A timeline or visual breadcrumb trail may show the sequence of atom movements and node activations, enhancing the time-travel experience.
* **State Inspection**: At any point during stepping (forward or backward), users can inspect the state of any node, including the atoms it has processed, its internal variables, and its outputs. This is vital for pinpointing where an atom's value changed unexpectedly or where logic diverged from the expectation.

---

## Example Programs (V1 Focus)

The initial version will demonstrate the system's capabilities with two specific programs.

### 1. Infix Expression Calculator

* **Input**: Mathematical infix expressions from `stdin` (e.g., `(3 + 5) * 2`).
* **Output**: The calculated result to `stdout`.
* **Node Types**: `InputNode`, `Tokenizer`, `InfixToPostfix`, `PostfixEvaluator`, `OutputNode`.

### 2. CSV to JSON Converter

* **Input**: CSV data from `stdin` (e.g., `Name,Age\nAlice,30\nBob,25`).
* **Output**: JSON representation of the data to `stdout`.
* **Node Types**: `InputNode`, `CSVTokenizer`, `HeaderExtractor`, `RecordAssembler`, `JSONFormatter`, `OutputNode`.

---

## Technical Considerations

* **Language**: Python with Pygame for the visual interface.
* **Atom Representation**: Python objects or dictionaries with `type` and `value` fields.
* **Node Interface**: Standardized methods for processing atoms (`receive`, `process`, `emit`).
* **Scheduler**: Manages node execution order and atom flow.
* **Serialization**: JSON/YAML for saving and loading graph definitions and potentially problem definitions.

---

## Future Enhancements

* More complex node types (e.g., loops, sub-graphs).
* User-defined custom nodes.
* Integration with external data sources/APIs.
* Performance optimizations for larger graphs and higher atom flow rates.
