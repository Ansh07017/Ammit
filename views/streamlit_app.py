import streamlit as st
import time
from models.game_state import GameState
from models.crocodile import DIRECTIONS, GRID_WIDTH, GRID_HEIGHT
import streamlit_hotkeys as hotkeys

def render_grid(game):
    grid = [['⬜' for _ in range(GRID_WIDTH)] for _ in range(GRID_HEIGHT)]
    # Place food
    fx, fy = game.food.position
    grid[fy][fx] = '🍎'
    # Place crocodile1 (green)
    for x, y in game.crocodile1.positions:
        if 0 <= y < GRID_HEIGHT and 0 <= x < GRID_WIDTH:
            grid[y][x] = '🐊' if (x, y) == game.crocodile1.positions[0] else '🟢'
    # Place crocodile2 (blue)
    for x, y in game.crocodile2.positions:
        if 0 <= y < GRID_HEIGHT and 0 <= x < GRID_WIDTH:
            grid[y][x] = '🐊' if (x, y) == game.crocodile2.positions[0] else '🔵'
    # Render as markdown
    grid_str = '\n'.join(''.join(row) for row in grid)
    st.markdown(f'<pre>{grid_str}</pre>', unsafe_allow_html=True)

def main():
    st.markdown("""
    <style>
    pre {
        font-size: 30px !important;
        line-height: 1.2 !important;
    }
    </style>
    """, unsafe_allow_html=True)
    st.title("Ammit Crocodile Game")
    st.write("A multiplayer game where two players control crocodiles to eat food and grow, avoiding collisions.")

    # Game key for joining
    game_key = st.text_input("Enter Game Key to join or create a game:", value="default_game")

    if game_key:
        if 'game' not in st.session_state or st.session_state.game.game_key != game_key:
            st.session_state.game = GameState(game_key)

        game = st.session_state.game

        if game.running:
            # Activate hotkeys
            hotkeys.activate([
                hotkeys.hk('p1_up', 'w'),
                hotkeys.hk('p1_down', 's'),
                hotkeys.hk('p1_left', 'a'),
                hotkeys.hk('p1_right', 'd'),
                hotkeys.hk('p2_up', 'ArrowUp'),
                hotkeys.hk('p2_down', 'ArrowDown'),
                hotkeys.hk('p2_left', 'ArrowLeft'),
                hotkeys.hk('p2_right', 'ArrowRight'),
            ])

            # Check for pressed keys
            if hotkeys.pressed('p1_up'):
                game.crocodile1.change_direction(DIRECTIONS['UP'])
            if hotkeys.pressed('p1_down'):
                game.crocodile1.change_direction(DIRECTIONS['DOWN'])
            if hotkeys.pressed('p1_left'):
                game.crocodile1.change_direction(DIRECTIONS['LEFT'])
            if hotkeys.pressed('p1_right'):
                game.crocodile1.change_direction(DIRECTIONS['RIGHT'])
            if hotkeys.pressed('p2_up'):
                game.crocodile2.change_direction(DIRECTIONS['UP'])
            if hotkeys.pressed('p2_down'):
                game.crocodile2.change_direction(DIRECTIONS['DOWN'])
            if hotkeys.pressed('p2_left'):
                game.crocodile2.change_direction(DIRECTIONS['LEFT'])
            if hotkeys.pressed('p2_right'):
                game.crocodile2.change_direction(DIRECTIONS['RIGHT'])

            # Update game
            game.update()

            # Render grid
            render_grid(game)

            # Scores
            st.write(f"Player 1 Length: {len(game.crocodile1.positions)}")
            st.write(f"Player 2 Length: {len(game.crocodile2.positions)}")

            # Auto-refresh for real-time feel
            time.sleep(0.5)
            st.rerun()
        else:
            st.write(f"Game Over! Winner: {game.winner}")
            if st.button("Restart Game"):
                st.session_state.game = GameState(game_key)
                st.rerun()

if __name__ == "__main__":
    main()
