import streamlit as st
import time
import base64
import os
from models.game_state import GameState, get_game_manager
from models.crocodile import DIRECTIONS, GRID_WIDTH, GRID_HEIGHT
import streamlit_hotkeys as hotkeys

# Helper to load images for the game
def get_image_base64(path):
    if os.path.exists(path):
        with open(path, "rb") as f:
            data = base64.b64encode(f.read()).decode()
            return f"data:image/png;base64,{data}"
    return None

def render_html_grid(game):
    # Load Assets
    croc1_img = get_image_base64("assets/emojis.com crocodile.png")
    croc2_img = get_image_base64("assets/emojis.com moonknight.png")
    food_img = "🍎" # Or use a path to an apple image

    grid_html = '<div style="display: grid; grid-template-columns: repeat(15, 30px); gap: 1px; background-color: #333; padding: 5px; border-radius: 5px; width: fit-content;">'
    
    # Create a lookup for positions
    c1_positions = game.crocodile1.positions
    c2_positions = game.crocodile2.positions
    food_pos = game.food.position

    for y in range(GRID_HEIGHT):
        for x in range(GRID_WIDTH):
            cell_content = ""
            bg_color = "#222" # Default empty cell
            
            if (x, y) == food_pos:
                cell_content = f"<div style='font-size: 20px;'>{food_img}</div>"
            elif (x, y) in c1_positions:
                if croc1_img:
                    cell_content = f"<img src='{croc1_img}' style='width:100%; height:100%;'>"
                else:
                    bg_color = "green"
            elif (x, y) in c2_positions:
                if croc2_img:
                    cell_content = f"<img src='{croc2_img}' style='width:100%; height:100%;'>"
                else:
                    bg_color = "blue"

            grid_html += f'<div style="width: 30px; height: 30px; background-color: {bg_color}; display: flex; align-items: center; justify-content: center; border-radius: 2px;">{cell_content}</div>'
    
    grid_html += '</div>'
    st.markdown(grid_html, unsafe_allow_html=True)

def main():
    st.set_page_config(page_title="Ammit Crocodile Game", layout="centered")
    st.title("🐊 Ammit Multiplayer")

    # 1. Multiplayer Setup
    game_manager = get_game_manager()
    game_key = st.text_input("Enter Game Key:", value="room1")
    player_role = st.selectbox("Select your Player:", ["Player 1 (WASD)", "Player 2 (Arrows)"])

    if game_key not in game_manager:
        game_manager[game_key] = GameState(game_key)
    
    game = game_manager[game_key]

    # 2. Controls (Using hotkeys)
    hotkeys.activate([
        hotkeys.hk('p1_up', 'w'), hotkeys.hk('p1_down', 's'), hotkeys.hk('p1_left', 'a'), hotkeys.hk('p1_right', 'd'),
        hotkeys.hk('p2_up', 'ArrowUp'), hotkeys.hk('p2_down', 'ArrowDown'), hotkeys.hk('p2_left', 'ArrowLeft'), hotkeys.hk('p2_right', 'ArrowRight'),
    ])

    # Update directions based on keys
    if player_role == "Player 1 (WASD)":
        if hotkeys.pressed('p1_up'): game.crocodile1.change_direction(DIRECTIONS['UP'])
        if hotkeys.pressed('p1_down'): game.crocodile1.change_direction(DIRECTIONS['DOWN'])
        if hotkeys.pressed('p1_left'): game.crocodile1.change_direction(DIRECTIONS['LEFT'])
        if hotkeys.pressed('p1_right'): game.crocodile1.change_direction(DIRECTIONS['RIGHT'])
    else:
        if hotkeys.pressed('p2_up'): game.crocodile2.change_direction(DIRECTIONS['UP'])
        if hotkeys.pressed('p2_down'): game.crocodile2.change_direction(DIRECTIONS['DOWN'])
        if hotkeys.pressed('p2_left'): game.crocodile2.change_direction(DIRECTIONS['LEFT'])
        if hotkeys.pressed('p2_right'): game.crocodile2.change_direction(DIRECTIONS['RIGHT'])

    # 3. Game Logic Update (Only one player needs to trigger the update)
    # To keep it simple, we update the game state every time the page reruns
    if game.running:
        game.update()
        render_html_grid(game)
        
        col1, col2 = st.columns(2)
        col1.metric("P1 Length", len(game.crocodile1.positions))
        col2.metric("P2 Length", len(game.crocodile2.positions))

        # Refresh for movement
        time.sleep(0.3)
        st.rerun()
    else:
        st.error(f"GAME OVER! Winner: {game.winner}")
        if st.button("Reset Game"):
            game_manager[game_key] = GameState(game_key)
            st.rerun()

if __name__ == "__main__":
    main()