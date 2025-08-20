## Connect Four AI with Reinforcement Learning

### Overview
An interactive Connect Four game built with Python and Pygame featuring hybrid AI opponents using Q-Learning, Deep Q-Networks (DQN, PyTorch), and Minimax with alpha-beta pruning. Includes a modern UI, sound effects, difficulty selection, and score tracking.

### Features
- Q-Learning agent with on-the-fly updates and saved Q-table
- DQN agent (PyTorch) with experience replay and target network
- Minimax with alpha-beta pruning for strategic play
- Difficulty levels: Easy, Medium, Hard, Expert
- Modern UI (hover effects, gradients), sounds, scoreboard

### Requirements
- Python 3.9+ recommended
- pip packages: pygame, numpy, torch, torchvision (optional), torchaudio (optional)

Install dependencies:
```bash
pip install pygame numpy torch
```

### Run the Game
```bash
python3 connect_four1.py
```

### Project Structure
- `connect_four1.py`: Main game with UI, Q-Learning, DQN, and Minimax
- `connect_four.py`: Alternate/earlier version (if present)
- `sounds/` (optional): Custom `drop.wav`, `win.wav`, `draw.wav`, `background.mp3`

### Training Artifacts
- Q-Learning saves `q_table.npy` after training if not found
- DQN saves `dqn_model.pth` after training if not found

### Controls
- Mouse to select columns and drop pieces
- Home/Restart buttons in the UI

### Notes
- On first run, if models are not found, the game may train briefly before starting
- For macOS, installing `torch` may require specific wheels; see PyTorch docs if needed

### License
Add your preferred license here (e.g., MIT).


