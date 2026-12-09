#class project
#Ransom Laughery, Torren
#Drawing app that uses Fourier series to draw images

#The window has two drawing panels and a frequency graph.
#Left clicks select or add points, dragging moves the selected point, and
#right clicks remove nearby points.

import json
import tkinter as tk
from tkinter import filedialog, messagebox
from pathlib import Path

import numpy as np
import pygame


WINDOW_SIZE = (1000, 760)
DRAWING_PANEL_HEIGHT = 540
RESAMPLED_POINT_COUNT = 256
FOURIER_TERMS = 32
INITIAL_CIRCLE_POINT_COUNT = 10
POINT_SELECTION_RADIUS = 10
POINT_RADIUS = 5
MINIMUM_POINT_COUNT = 3

PANEL_BACKGROUND = (150, 150, 150)
SPECTRUM_BACKGROUND = (26, 37, 49)
X_GRAPH_COLOR = (78, 205, 190)
Y_GRAPH_COLOR = (255, 166, 105)
CACHE_FORMAT = "fourier-reconstruction-cache"
CACHE_VERSION = 1
IMPORT_BUTTON_RECT = pygame.Rect(WINDOW_SIZE[0] - 118, 10, 108, 32)
EXPORT_BUTTON_RECT = pygame.Rect(WINDOW_SIZE[0] - 234, 10, 108, 32)
BUTTON_COLOR = (235, 240, 244)
BUTTON_TEXT_COLOR = (35, 45, 55)


def draw_cache_buttons(screen: pygame.Surface, font: pygame.font.Font):
    """Draw the cache import and export controls in the upper-right corner."""
    for rect, label in (
        (IMPORT_BUTTON_RECT, "Import cache"),
        (EXPORT_BUTTON_RECT, "Export cache"),
    ):
        pygame.draw.rect(screen, BUTTON_COLOR, rect, border_radius=5)
        pygame.draw.rect(screen, (65, 80, 95), rect, 1, border_radius=5)
        rendered_label = font.render(label, True, BUTTON_TEXT_COLOR)
        screen.blit(rendered_label, rendered_label.get_rect(center=rect.center))


def choose_cache_path(save: bool):
    """Open a native dialog and return the selected cache path, or None."""
    root = tk.Tk()
    root.withdraw()
    try:
        dialog = filedialog.asksaveasfilename if save else filedialog.askopenfilename
        return dialog(
            parent=root,
            title="Export Fourier cache" if save else "Import Fourier cache",
            defaultextension=".json",
            filetypes=(("Fourier cache", "*.json"), ("All files", "*.*")),
        )
    finally:
        root.destroy()


def save_fourier_cache(path, points: list, fourier_cache: dict):
    """Write source points and all derived Fourier cache data as JSON."""
    payload = {
        "format": CACHE_FORMAT,
        "version": CACHE_VERSION,
        "points": points,
        "cache": {
            "coefficients": {
                name: float(value)
                for name, value in fourier_cache["coefficients"].items()
            },
            "reconstruction": fourier_cache["reconstruction"].tolist(),
            "x_amplitudes": fourier_cache["x_amplitudes"].tolist(),
            "y_amplitudes": fourier_cache["y_amplitudes"].tolist(),
        },
    }
    with Path(path).open("w", encoding="utf-8") as cache_file:
        json.dump(payload, cache_file, indent=2, allow_nan=False)


def load_fourier_cache(path, panel_width: int, panel_height: int):
    """Load and validate a cache, returning its editable points and derived data."""
    with Path(path).open("r", encoding="utf-8") as cache_file:
        payload = json.load(cache_file)

    if not isinstance(payload, dict):
        raise ValueError("The cache file must contain a JSON object.")
    if payload.get("format") != CACHE_FORMAT or payload.get("version") != CACHE_VERSION:
        raise ValueError("This file is not a supported Fourier cache.")

    points = np.asarray(payload["points"], dtype=float)
    if (points.ndim != 2 or points.shape[1] != 2
            or len(points) < MINIMUM_POINT_COUNT or not np.isfinite(points).all()):
        raise ValueError("The cache must contain at least three valid 2D points.")
    if (np.any(points[:, 0] < POINT_RADIUS)
            or np.any(points[:, 0] > panel_width - POINT_RADIUS - 1)
            or np.any(points[:, 1] < POINT_RADIUS)
            or np.any(points[:, 1] > panel_height - POINT_RADIUS - 1)):
        raise ValueError("The cache contains points outside the drawing area.")

    cache_data = payload["cache"]
    if not isinstance(cache_data, dict) or not isinstance(cache_data.get("coefficients"), dict):
        raise ValueError("The cache is missing its Fourier data.")
    coefficients = {
        name: float(value)
        for name, value in cache_data["coefficients"].items()
    }
    expected_coefficient_names = {"a0", "c0"}
    for n in range(1, FOURIER_TERMS + 1):
        expected_coefficient_names.update(
            (f"a{n}", f"b{n}", f"c{n}", f"d{n}")
        )
    if set(coefficients) != expected_coefficient_names:
        raise ValueError("The cache has an unexpected set of Fourier coefficients.")

    reconstruction = np.asarray(cache_data["reconstruction"], dtype=float)
    x_amplitudes = np.asarray(cache_data["x_amplitudes"], dtype=float)
    y_amplitudes = np.asarray(cache_data["y_amplitudes"], dtype=float)
    if reconstruction.shape != (RESAMPLED_POINT_COUNT * 4, 2):
        raise ValueError("The cache has an invalid reconstruction point array.")
    if x_amplitudes.shape != (FOURIER_TERMS,) or y_amplitudes.shape != (FOURIER_TERMS,):
        raise ValueError("The cache has invalid frequency amplitudes.")
    if not (np.isfinite(list(coefficients.values())).all()
            and np.isfinite(reconstruction).all()
            and np.isfinite(x_amplitudes).all()
            and np.isfinite(y_amplitudes).all()):
        raise ValueError("The cache contains non-finite numeric values.")

    return points.astype(int).tolist(), {
        "coefficients": coefficients,
        "reconstruction": reconstruction,
        "x_amplitudes": x_amplitudes,
        "y_amplitudes": y_amplitudes,
    }


def show_cache_error(message: str):
    """Display a file-operation error without stopping the drawing app."""
    root = tk.Tk()
    root.withdraw()
    try:
        messagebox.showerror("Fourier cache error", message, parent=root)
    finally:
        root.destroy()


def draw_user_panel(screen: pygame.Surface, points: list, selected_index: int = None):
    """Draw the original user-created path in the left panel."""
    screen_width = screen.get_width()
    panel_width = screen_width // 2

    pygame.draw.rect(
        screen, PANEL_BACKGROUND,
        (0, 0, panel_width, DRAWING_PANEL_HEIGHT)
    )
    pygame.draw.line(
        screen, (0, 0, 0),
        (panel_width, 0), (panel_width, DRAWING_PANEL_HEIGHT), 2
    )

    if len(points) > 1:
        pygame.draw.lines(screen, (0, 120, 255), True, points, 3)

    for index, point in enumerate(points):
        if index == selected_index:
            pygame.draw.circle(screen, (255, 195, 70), point, POINT_RADIUS + 3)
            pygame.draw.circle(screen, (85, 55, 20), point, POINT_RADIUS + 3, 2)
        else:
            pygame.draw.circle(screen, (220, 40, 40), point, POINT_RADIUS)


def is_inside_drawing_panel(pos: tuple, panel_width: int):
    """Return whether a mouse position is within the original drawing panel."""
    return 0 <= pos[0] < panel_width and 0 <= pos[1] < DRAWING_PANEL_HEIGHT


def clamp_point_to_drawing_area(pos: tuple, panel_width: int):
    """Clamp a point center so it remains fully visible inside the drawing panel."""
    minimum_x = POINT_RADIUS
    maximum_x = max(minimum_x, panel_width - POINT_RADIUS - 1)
    minimum_y = POINT_RADIUS
    maximum_y = max(minimum_y, DRAWING_PANEL_HEIGHT - POINT_RADIUS - 1)
    return (
        min(max(int(round(pos[0])), minimum_x), maximum_x),
        min(max(int(round(pos[1])), minimum_y), maximum_y),
    )


def find_nearby_point(points: list, pos: tuple, selection_radius=POINT_SELECTION_RADIUS):
    """Return the index of the closest point within the selection radius."""
    if not points:
        return None

    distances_squared = [
        (point[0] - pos[0]) ** 2 + (point[1] - pos[1]) ** 2
        for point in points
    ]
    closest_index = int(np.argmin(distances_squared))
    if distances_squared[closest_index] <= selection_radius ** 2:
        return closest_index
    return None


def get_closest_point_indices(points: list, pos: tuple):
    """
    Return the endpoints of the closest segment in the closed path.

    Measuring distance to segments avoids inserting after a nearby vertex that
    is not actually adjacent to the other nearby vertex.
    """
    if len(points) < 2:
        return None

    click = np.asarray(pos, dtype=float)
    coordinates = np.asarray(points, dtype=float)
    segment_starts = coordinates
    segment_ends = np.roll(coordinates, -1, axis=0)
    segment_vectors = segment_ends - segment_starts
    segment_lengths_squared = np.sum(segment_vectors ** 2, axis=1)

    # Project the click onto every segment, clamping each projection to its ends.
    safe_lengths_squared = np.where(segment_lengths_squared > 0, segment_lengths_squared, 1)
    fractions = np.sum((click - segment_starts) * segment_vectors, axis=1)
    fractions = np.clip(fractions / safe_lengths_squared, 0, 1)
    projections = segment_starts + fractions[:, np.newaxis] * segment_vectors
    distances_squared = np.sum((projections - click) ** 2, axis=1)
    segment_index = int(np.argmin(distances_squared))
    return segment_index, (segment_index + 1) % len(points)


def handle_left_click(points: list, pos: tuple, panel_width: int):
    """
    Select a nearby point, or add one when the click hits empty panel space.
    Should insert the point between the two closest points.
    Return the index of the selected or added point, and a boolean indicating whether a new point was added.
    """
    if not is_inside_drawing_panel(pos, panel_width):
        return None, False

    nearby_index = find_nearby_point(points, pos)
    if nearby_index is not None:
        return nearby_index, False

    insertion_point = clamp_point_to_drawing_area(pos, panel_width)
    closest_indices = get_closest_point_indices(points, insertion_point)
    if closest_indices is None:
        points.append(insertion_point)
        return len(points) - 1, True

    first_index, second_index = closest_indices
    insertion_index = second_index if second_index > first_index else len(points)
    points.insert(insertion_index, insertion_point)
    return insertion_index, True


def move_selected_point(points: list, selected_index: int, pos: tuple, panel_width: int):
    """Move a selected point, clamping it to the original drawing panel."""
    if selected_index is None or not 0 <= selected_index < len(points):
        return False

    new_position = clamp_point_to_drawing_area(pos, panel_width)
    if points[selected_index] == new_position:
        return False

    points[selected_index] = new_position
    return True


def remove_user_point(points, pos, panel_width):
    """Remove the nearest point to a right-click, preserving at least three."""
    if not is_inside_drawing_panel(pos, panel_width):
        return False
    if len(points) <= MINIMUM_POINT_COUNT:
        return False

    nearby_index = find_nearby_point(points, pos)
    if nearby_index is not None:
        points.pop(nearby_index)
        return True
    return False


def generate_initial_circle(panel_width: int, panel_height: int):
    """Create an evenly sampled circle centered within the drawing panel."""
    center_x = panel_width / 2
    center_y = panel_height / 2
    radius = min(panel_width, panel_height) / 3
    angles = np.linspace(
        0, 2 * np.pi, INITIAL_CIRCLE_POINT_COUNT, endpoint=False
    )
    return [
        (round(center_x + radius * np.cos(angle)),
         round(center_y + radius * np.sin(angle)))
        for angle in angles
    ]


def resample_points(points: list, num_samples: int = RESAMPLED_POINT_COUNT):
    """Return evenly spaced samples along a closed path."""
    if num_samples <= 0 or points is None:
        return np.empty((0, 2), dtype=float)

    coordinates = np.asarray(points, dtype=float)
    if coordinates.ndim != 2 or coordinates.shape[1] != 2:
        return np.empty((0, 2), dtype=float)
    if len(coordinates) < 2:
        return np.empty((0, 2), dtype=float)

    closed_path = np.vstack((coordinates, coordinates[0]))
    segment_lengths = np.linalg.norm(np.diff(closed_path, axis=0), axis=1)
    total_length = np.sum(segment_lengths)

    if total_length == 0:
        return np.repeat(coordinates[:1], num_samples, axis=0)

    cumulative_lengths = np.concatenate(([0.0], np.cumsum(segment_lengths)))
    distances = np.linspace(0, total_length, num_samples, endpoint=False)
    segment_indices = np.searchsorted(cumulative_lengths, distances, side="right") - 1
    segment_indices = np.minimum(segment_indices, len(segment_lengths) - 1)

    segment_starts = closed_path[segment_indices]
    segment_vectors = closed_path[segment_indices + 1] - segment_starts
    segment_offsets = distances - cumulative_lengths[segment_indices]
    fractions = segment_offsets / segment_lengths[segment_indices]

    return segment_starts + segment_vectors * fractions[:, np.newaxis]


def calculate_fourier_series(points: list, num_terms: int):
    """Calculate real-valued Fourier coefficients for sampled X and Y coordinates."""
    coordinates = np.asarray(points, dtype=float)
    if coordinates.size == 0:
        coordinates = np.empty((0, 2), dtype=float)
    if coordinates.ndim != 2 or coordinates.shape[1] != 2:
        raise ValueError("points must be an array of 2D coordinates")

    sample_count = len(coordinates)
    if sample_count == 0:
        coefficients = {"a0": 0.0, "c0": 0.0}
        for n in range(1, num_terms + 1):
            coefficients.update({
                f"a{n}": 0.0, f"b{n}": 0.0,
                f"c{n}": 0.0, f"d{n}": 0.0,
            })
        return coefficients

    t = np.linspace(0, 2 * np.pi, sample_count, endpoint=False)
    x = coordinates[:, 0]
    y = coordinates[:, 1]

    coefficients = {
        "a0": np.mean(x),
        "c0": np.mean(y),
    }

    for n in range(1, num_terms + 1):
        coefficients[f"a{n}"] = (2 / sample_count) * np.sum(x * np.cos(n * t))
        coefficients[f"b{n}"] = (2 / sample_count) * np.sum(x * np.sin(n * t))
        coefficients[f"c{n}"] = (2 / sample_count) * np.sum(y * np.cos(n * t))
        coefficients[f"d{n}"] = (2 / sample_count) * np.sum(y * np.sin(n * t))

    return coefficients


def build_fourier_cache(points: list):
    """Resample a drawing and cache its coefficients, reconstruction, and spectrum."""
    if len(points) < 2:
        return None

    sampled_points = resample_points(points)
    if len(sampled_points) == 0:
        return None

    coefficients = calculate_fourier_series(sampled_points, FOURIER_TERMS)
    t = np.linspace(0, 2 * np.pi, RESAMPLED_POINT_COUNT * 4, endpoint=False)

    x_values = np.full_like(t, coefficients["a0"])
    y_values = np.full_like(t, coefficients["c0"])
    x_amplitudes = []
    y_amplitudes = []

    for n in range(1, FOURIER_TERMS + 1):
        x_values += (
            coefficients[f"a{n}"] * np.cos(n * t)
            + coefficients[f"b{n}"] * np.sin(n * t)
        )
        y_values += (
            coefficients[f"c{n}"] * np.cos(n * t)
            + coefficients[f"d{n}"] * np.sin(n * t)
        )
        x_amplitudes.append(np.hypot(coefficients[f"a{n}"], coefficients[f"b{n}"]))
        y_amplitudes.append(np.hypot(coefficients[f"c{n}"], coefficients[f"d{n}"]))

    return {
        "coefficients": coefficients,
        "reconstruction": np.column_stack((x_values, y_values)),
        "x_amplitudes": np.asarray(x_amplitudes),
        "y_amplitudes": np.asarray(y_amplitudes),
    }


def draw_fourier_panel(screen: pygame.Surface, fourier_cache: dict, font: pygame.font.Font):
    """Draw the cached reconstruction centered and scaled in the right panel."""
    screen_width, screen_height = screen.get_size()
    panel_width = screen_width // 2
    panel_rect = pygame.Rect(
        panel_width, 0, screen_width - panel_width, DRAWING_PANEL_HEIGHT
    )
    pygame.draw.rect(screen, PANEL_BACKGROUND, panel_rect)
    pygame.draw.line(
        screen, (0, 0, 0),
        (panel_width, 0), (panel_width, DRAWING_PANEL_HEIGHT), 2
    )
    screen.blit(font.render("Fourier reconstruction", True, (45, 55, 65)),
                (panel_width + 18, 16))

    if fourier_cache is None:
        return

    points = fourier_cache["reconstruction"]
    minimum = np.min(points, axis=0)
    maximum = np.max(points, axis=0)
    shape_size = maximum - minimum
    margin = 36
    available_width = max(1, panel_rect.width - 2 * margin)
    available_height = max(1, DRAWING_PANEL_HEIGHT - 2 * margin - 24)
    scale_x = available_width / shape_size[0] if shape_size[0] > 0 else float("inf")
    scale_y = available_height / shape_size[1] if shape_size[1] > 0 else float("inf")
    scale = min(scale_x, scale_y)
    if not np.isfinite(scale):
        scale = max(scale_x if np.isfinite(scale_x) else 0,
                    scale_y if np.isfinite(scale_y) else 0)

    center = (minimum + maximum) / 2
    panel_center = np.array([
        panel_rect.centerx,
        (DRAWING_PANEL_HEIGHT + 24) / 2,
    ])
    screen_points = (points - center) * scale + panel_center
    screen_points = np.rint(screen_points).astype(int)
    pygame.draw.lines(screen, (40, 160, 90), True, screen_points.tolist(), 3)


def draw_spectrum_panel(screen: pygame.Surface, fourier_cache: dict, font: pygame.font.Font):
    """Draw X and Y Fourier amplitudes against frequency."""
    screen_width, screen_height = screen.get_size()
    panel_top = DRAWING_PANEL_HEIGHT
    pygame.draw.rect(
        screen, SPECTRUM_BACKGROUND,
        (0, panel_top, screen_width, screen_height - panel_top)
    )
    screen.blit(
        font.render("FOURIER FREQUENCY SPECTRUM", True, (225, 235, 240)),
        (20, panel_top + 12)
    )

    plot_left = 88
    plot_right = screen_width - 28
    plot_top = panel_top + 48
    plot_bottom = panel_top + 164
    plot_width = plot_right - plot_left
    plot_height = plot_bottom - plot_top

    if fourier_cache is None:
        message = font.render("At least three points are required.", True, (165, 180, 190))
        screen.blit(message, message.get_rect(center=(screen_width // 2, panel_top + 108)))
        return

    x_amplitudes = fourier_cache["x_amplitudes"]
    y_amplitudes = fourier_cache["y_amplitudes"]
    frequency_count = min(len(x_amplitudes), len(y_amplitudes))
    if frequency_count == 0:
        return

    max_amplitude = max(
        float(np.max(x_amplitudes[:frequency_count])),
        float(np.max(y_amplitudes[:frequency_count])),
    )
    amplitude_scale = max_amplitude * 1.1 if max_amplitude > 0 else 1.0

    for tick in range(5):
        fraction = tick / 4
        y = round(plot_bottom - fraction * plot_height)
        pygame.draw.line(
            screen, (54, 68, 80),
            (plot_left, y), (plot_right, y), 1
        )
        value = amplitude_scale * fraction
        tick_label = font.render(f"{value:.2g}", True, (165, 180, 190))
        screen.blit(tick_label, (plot_left - tick_label.get_width() - 9, y - 8))

    frequency_ticks = sorted(set((1, max(1, frequency_count // 4),
                                  max(1, frequency_count // 2),
                                  max(1, 3 * frequency_count // 4),
                                  frequency_count)))
    for frequency in frequency_ticks:
        x = plot_left + round(
            (frequency - 1) * plot_width / max(1, frequency_count - 1)
        )
        pygame.draw.line(
            screen, (48, 62, 74),
            (x, plot_top), (x, plot_bottom), 1
        )
        tick_label = font.render(str(frequency), True, (165, 180, 190))
        screen.blit(
            tick_label,
            tick_label.get_rect(midtop=(x, plot_bottom + 3))
        )

    pygame.draw.line(
        screen, (145, 160, 170),
        (plot_left, plot_top), (plot_left, plot_bottom), 1
    )
    pygame.draw.line(
        screen, (145, 160, 170),
        (plot_left, plot_bottom), (plot_right, plot_bottom), 1
    )

    def graph_points(amplitudes):
        return [
            (
                round(plot_left + index * plot_width / max(1, frequency_count - 1)),
                round(plot_bottom - amplitude / amplitude_scale * plot_height),
            )
            for index, amplitude in enumerate(amplitudes[:frequency_count])
        ]

    for amplitudes, color in (
        (x_amplitudes, X_GRAPH_COLOR),
        (y_amplitudes, Y_GRAPH_COLOR),
    ):
        curve = graph_points(amplitudes)
        if len(curve) > 1:
            pygame.draw.lines(screen, color, False, curve, 2)
        elif curve:
            pygame.draw.circle(screen, color, curve[0], 3)

    x_legend = screen_width - 250
    legend_y = panel_top + 16
    for label, color, offset in (
        ("X component", X_GRAPH_COLOR, -40),
        ("Y component", Y_GRAPH_COLOR, 100),
    ):
        pygame.draw.line(
            screen, color,
            (x_legend + offset, legend_y + 8),
            (x_legend + offset + 18, legend_y + 8), 3
        )
        screen.blit(
            font.render(label, True, (205, 218, 226)),
            (x_legend + offset + 24, legend_y)
        )

    amplitude_label = pygame.transform.rotate(
        font.render("Amplitude", True, (205, 218, 226)), 90
    )
    screen.blit(
        amplitude_label,
        amplitude_label.get_rect(center=(18, (plot_top + plot_bottom) // 2))
    )
    frequency_label = font.render("Frequency (n)", True, (205, 218, 226))
    screen.blit(
        frequency_label,
        frequency_label.get_rect(center=(screen_width // 2, screen_height - 13))
    )


def main():
    """Run the Fourier drawing application."""
    pygame.init()
    screen = pygame.display.set_mode(WINDOW_SIZE)
    pygame.display.set_caption("Fourier Drawing App")
    label_font = pygame.font.Font(None, 24)

    panel_width = screen.get_width() // 2
    points = generate_initial_circle(panel_width, DRAWING_PANEL_HEIGHT)
    fourier_cache = None
    cache_dirty = True
    selected_index = None
    dragging = False
    running = True

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1 and IMPORT_BUTTON_RECT.collidepoint(event.pos):
                    try:
                        selected_path = choose_cache_path(save=False)
                        if selected_path:
                            points, fourier_cache = load_fourier_cache(
                                selected_path, panel_width, DRAWING_PANEL_HEIGHT
                            )
                            selected_index = None
                            dragging = False
                            cache_dirty = False
                    except (OSError, ValueError, TypeError, KeyError) as error:
                        show_cache_error(str(error))
                elif event.button == 1 and EXPORT_BUTTON_RECT.collidepoint(event.pos):
                    try:
                        selected_path = choose_cache_path(save=True)
                        if selected_path:
                            if cache_dirty:
                                fourier_cache = build_fourier_cache(points)
                                cache_dirty = False
                            if fourier_cache is None:
                                raise ValueError("There is no Fourier cache to export.")
                            save_fourier_cache(selected_path, points, fourier_cache)
                    except (OSError, ValueError, TypeError, KeyError) as error:
                        show_cache_error(str(error))
                elif event.button == 1 and is_inside_drawing_panel(event.pos, panel_width):
                    selected_index, point_added = handle_left_click(
                        points, event.pos, panel_width
                    )
                    dragging = selected_index is not None
                    cache_dirty = cache_dirty or point_added
                elif event.button == 3:
                    if remove_user_point(points, event.pos, panel_width):
                        selected_index = None
                        dragging = False
                        cache_dirty = True
            elif event.type == pygame.MOUSEMOTION:
                buttons = getattr(event, "buttons", (False, False, False))
                if dragging and buttons[0]:
                    if move_selected_point(
                        points, selected_index, event.pos, panel_width
                    ):
                        cache_dirty = True
            elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                dragging = False

        if cache_dirty:
            fourier_cache = build_fourier_cache(points)
            cache_dirty = False

        screen.fill((255, 255, 255))
        draw_user_panel(screen, points, selected_index)
        draw_fourier_panel(screen, fourier_cache, label_font)
        draw_cache_buttons(screen, label_font)
        draw_spectrum_panel(screen, fourier_cache, label_font)
        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()
