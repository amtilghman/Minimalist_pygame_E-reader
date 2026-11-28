import pygame
import sys
import os

# --- Configuration ---
WIDTH, HEIGHT = 800, 600
FPS = 60

# Colors
BG_COLOR = (0, 0, 0)
TEXT_COLOR = (150, 150, 150)  # Grey

# Reading Speed & Animation
# ~250 WPM = ~4 words per second = ~20-25 characters per second
CHAR_DELAY_MS = 40      # Milliseconds between each character
FLOAT_SPEED = 0.5       # Pixels to move up per frame
FADE_SPEED = 1.0        # Alpha to lose per frame (out of 255)
LINE_PAUSE_MS = 300     # Brief pause at the end of a line before the next starts

BASE_Y = 400            # The Y-coordinate where text is actively written
MARGIN = 50             # Left and right padding for the text


def wrap_text(text, font, max_width):
    """Wraps text into a list of lines that fit within max_width."""
    paragraphs = text.split('\n')
    lines = []
    
    for p in paragraphs:
        if not p.strip():
            lines.append(" ") # Preserve paragraph breaks
            continue
            
        words = p.split()
        current_line = []
        for word in words:
            test_line = ' '.join(current_line + [word])
            width, _ = font.size(test_line)
            if width <= max_width:
                current_line.append(word)
            else:
                lines.append(' '.join(current_line))
                current_line = [word]
        if current_line:
            lines.append(' '.join(current_line))
            
    return lines


def main():
    # 1. Parse command line arguments
    if len(sys.argv) < 2:
        print("Usage: python ereader.py <filename.txt>")
        sys.exit(1)

    filepath = sys.argv[1]
    if not os.path.exists(filepath):
        print(f"Error: File '{filepath}' not found.")
        sys.exit(1)
        
    if not filepath.lower().endswith('.txt'):
        print("Warning: Only .txt files are officially supported.")

    with open(filepath, 'r', encoding='utf-8') as f:
        raw_text = f.read()

    # 2. Initialize Pygame
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Pygame-ce E-Reader")
    clock = pygame.time.Clock()

    # Font setup
    font = pygame.font.SysFont(None, 42)
    wrapped_lines = wrap_text(raw_text, font, WIDTH - (2 * MARGIN))

    # 3. State Management
    active_line_idx = 0
    active_line_target = wrapped_lines[0] if wrapped_lines else ""
    active_line_current = ""
    char_idx = 0

    last_char_time = pygame.time.get_ticks()
    
    # Stores dicts of previously written lines: {'surface': Surface, 'y': float, 'alpha': float}
    floating_lines = []

    running = True
    while running:
        current_time = pygame.time.get_ticks()

        # Handle Events
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False

        # Handle Text Generation (Typing)
        if active_line_idx < len(wrapped_lines):
            if current_time - last_char_time > CHAR_DELAY_MS:
                if char_idx < len(active_line_target):
                    active_line_current += active_line_target[char_idx]
                    char_idx += 1
                    last_char_time = current_time
                else:
                    # Line is complete, push it to floating lines
                    if active_line_current.strip():
                        surf = font.render(active_line_current, True, TEXT_COLOR)
                        floating_lines.append({
                            'surface': surf,
                            'y': BASE_Y,
                            'alpha': 255.0
                        })
                    
                    # Advance to next line
                    active_line_idx += 1
                    if active_line_idx < len(wrapped_lines):
                        active_line_target = wrapped_lines[active_line_idx]
                        active_line_current = ""
                        char_idx = 0
                        # Add a short delay before typing the next line
                        last_char_time = current_time + LINE_PAUSE_MS

        # Handle Floating & Fading Animation
        for fl in floating_lines:
            fl['y'] -= FLOAT_SPEED
            fl['alpha'] -= FADE_SPEED
            
        # Clean up lines that have fully faded out
        floating_lines = [fl for fl in floating_lines if fl['alpha'] > 0]

        # Render Frame
        screen.fill(BG_COLOR)

        # 1. Render all completed, floating lines
        for fl in floating_lines:
            fl['surface'].set_alpha(int(fl['alpha']))
            screen.blit(fl['surface'], (MARGIN, int(fl['y'])))

        # 2. Render the active line currently being typed
        if active_line_current:
            active_surf = font.render(active_line_current, True, TEXT_COLOR)
            screen.blit(active_surf, (MARGIN, BASE_Y))

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()