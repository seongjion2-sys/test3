import base64
import json
from io import BytesIO
import PIL.Image
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="Galar Region RPG - Animated Engine",
    layout="wide",
    page_icon="🎮",
)

# 주요 지역 맵 좌표 데이터 (원본 맵 비율 기준)
LOCATIONS = {
    "Postwick (펄롱마을)": {
        "x": 200,
        "y": 880,
        "desc": "조용한 시골 마을 펄롱마을입니다.",
    },
    "Route 1 (1번 도로)": {"x": 710, "y": 880, "desc": "1번 도로입니다."},
    "Route 2 (2번 도로)": {
        "x": 500,
        "y": 880,
        "desc": "2번 도로입니다. 호수가 보입니다.",
    },
    "Motostoke (엔진시티)": {
        "x": 500,
        "y": 660,
        "desc": "증기기관의 도시 엔진시티입니다.",
    },
    "Route 3 (3번 도로)": {"x": 310, "y": 670, "desc": "3번 도로입니다."},
    "Turffield (터프마을)": {
        "x": 190,
        "y": 640,
        "desc": "지상화가 그려진 터프마을입니다.",
    },
    "Route 6 (6번 도로)": {
        "x": 250,
        "y": 440,
        "desc": "6번 도로입니다. 황야로 이어집니다.",
    },
    "Stow-on-Side (레터마을)": {
        "x": 100,
        "y": 380,
        "desc": "유적이 서려있는 레터마을입니다.",
    },
    "Ballonlea (아라베스크마을)": {
        "x": 210,
        "y": 150,
        "desc": "버섯과 빛이 가득한 아라베스크마을입니다.",
    },
    "Hammerlocke (너클시티)": {
        "x": 480,
        "y": 420,
        "desc": "성벽으로 둘러싸인 너클시티입니다.",
    },
    "Route 7 (7번 도로)": {"x": 480, "y": 280, "desc": "7번 도로입니다."},
    "Route 8 (8번 도로)": {
        "x": 620,
        "y": 280,
        "desc": "설원으로 연결되는 8번 도로입니다.",
    },
    "Circhester (키르쿠스마을)": {
        "x": 730,
        "y": 280,
        "desc": "눈으로 덮인 키르쿠스마을입니다.",
    },
    "Route 9 (9번 도로)": {
        "x": 830,
        "y": 280,
        "desc": "해안가로 이어지는 9번 도로입니다.",
    },
    "Spikemuth (스파이크마을)": {
        "x": 930,
        "y": 230,
        "desc": "네온사인이 빛나는 스파이크마을입니다.",
    },
    "Hulbury (바우마을)": {
        "x": 840,
        "y": 600,
        "desc": "바다가 보이는 항구도시 바우마을입니다.",
    },
    "Wyndon (슛시티)": {
        "x": 480,
        "y": 100,
        "desc": "포켓몬 리그가 열리는 슛시티입니다.",
    },
}

locations_json = json.dumps(LOCATIONS)

st.title("🎮 가라르 지방 2D RPG (원본 맵 디테일 & 4방향 모션 엔진)")

uploaded_file = st.file_uploader(
    "원본 가라르 지방 맵 이미지를 업로드해 주세요 (JPG/PNG)",
    type=["png", "jpg", "jpeg"],
)

img_base64 = ""
if uploaded_file is not None:
    img = PIL.Image.open(uploaded_file)
    buffered = BytesIO()
    img.save(buffered, format="PNG")
    img_base64 = base64.b64encode(buffered.getvalue()).decode()
else:
    st.info(
        "💡 위 버튼을 통해 **제시해주신 원본 맵 이미지**를 업로드하면 원본 프레임 그대로 렌더링됩니다."
    )

# HTML5 Canvas 2D 엔진 (스크롤 & 애니메이션 렌더링)
rpg_game_html = f"""
<!DOCTYPE html>
<html>
<head>
<style>
  body {{
    background-color: #0d0f12;
    color: white;
    font-family: 'Malgun Gothic', sans-serif;
    display: flex;
    flex-direction: column;
    align-items: center;
    margin: 0;
    padding: 10px;
    user-select: none;
  }}
  #game-container {{
    position: relative;
    border: 4px solid #2c3e50;
    border-radius: 10px;
    background: #000;
    box-shadow: 0 10px 25px rgba(0,0,0,0.8);
    overflow: hidden;
  }}
  canvas {{
    display: block;
    image-rendering: pixelated; /* 도트 디테일 100% 유지 */
  }}
  #ui-box {{
    width: 960px;
    height: 80px;
    background: linear-gradient(to bottom, #ffffff, #f1f2f6);
    border: 4px solid #2c3e50;
    border-radius: 8px;
    margin-top: 10px;
    padding: 10px 18px;
    box-sizing: border-box;
    display: flex;
    justify-content: space-between;
    align-items: center;
    color: #1e272e;
  }}
  #location-title {{
    font-size: 17px;
    font-weight: bold;
    color: #e74c3c;
    margin-bottom: 2px;
  }}
  #location-desc {{
    font-size: 13.5px;
    color: #485460;
  }}
  .controls-guide {{
    margin-top: 8px;
    font-size: 13px;
    color: #808e9b;
    text-align: center;
  }}
  .key-badge {{
    background: #2c3e50;
    color: #fff;
    padding: 2px 6px;
    border-radius: 4px;
    font-size: 11px;
  }}
</style>
</head>
<body>

<div id="game-container">
  <canvas id="gameCanvas" width="960" height="540"></canvas>
  <canvas id="offCanvas" style="display:none;"></canvas>
</div>

<div id="ui-box">
  <div>
    <div id="location-title">📍 Postwick (펄롱마을)</div>
    <div id="location-desc">당신과 라이벌의 모험이 시작되는 평화로운 시골 마을입니다.</div>
  </div>
  <div style="text-align: right; font-size:12px; color:#57606f;">
    🏃 [Shift] 대시 이동<br>
    🚶 4방향 이동 애니메이션 적용
  </div>
</div>

<div class="controls-guide">
  🎮 이동: <span class="key-badge">방향키</span> / <span class="key-badge">W A S D</span> &nbsp;|&nbsp; 
  🏃 달리스타일: <span class="key-badge">Shift</span>
</div>

<script>
const canvas = document.getElementById("gameCanvas");
const ctx = canvas.getContext("2d");

const offCanvas = document.getElementById("offCanvas");
const offCtx = offCanvas.getContext("2d");

const locTitle = document.getElementById("location-title");
const locDesc = document.getElementById("location-desc");

const locations = {locations_json};
let imgB64 = "{img_base64}";

let mapImg = new Image();
let mapLoaded = false;

if (imgB64) {{
  mapImg.src = "data:image/png;base64," + imgB64;
  mapImg.onload = () => {{
    mapLoaded = true;
    offCanvas.width = mapImg.naturalWidth;
    offCanvas.height = mapImg.naturalHeight;
    offCtx.drawImage(mapImg, 0, 0);
  }};
}}

// 플레이어 속성 및 애니메이션 프레임
let player = {{
  x: 200,
  y: 880,
  speed: 2.5,
  direction: 'down',
  isMoving: false,
  animTick: 0,
  animFrame: 0
}};

const keys = {{}};

window.addEventListener("keydown", (e) => {{ keys[e.key.toLowerCase()] = true; }});
window.addEventListener("keyup", (e) => {{ keys[e.key.toLowerCase()] = false; }});

// 4방향 픽셀 도트 스프라이트 데이터
// 1:검은 외곽선, 2:빨강(모자/옷), 3:흰색(챙), 4:살구색(피부), 5:파랑(바지)
const spriteFrames = {{
  down: [
    [
      [0,0,0,0,1,1,1,1,1,1,0,0,0,0,0,0],
      [0,0,0,1,2,2,2,2,2,2,1,0,0,0,0,0],
      [0,0,1,2,2,2,2,2,2,2,2,1,0,0,0,0],
      [0,0,1,2,2,3,3,3,3,2,2,1,0,0,0,0],
      [0,1,1,3,3,3,3,3,3,3,3,1,1,0,0,0],
      [0,1,4,1,1,1,1,1,1,1,1,4,1,0,0,0],
      [0,1,4,4,1,4,4,4,4,1,4,4,1,0,0,0],
      [0,0,1,4,4,4,4,4,4,4,4,1,0,0,0,0],
      [0,0,0,1,1,1,1,1,1,1,1,0,0,0,0,0],
      [0,0,1,5,2,2,3,3,2,2,5,1,0,0,0,0],
      [0,1,4,5,2,2,2,2,2,2,5,4,1,0,0,0],
      [0,1,4,1,2,2,2,2,2,2,1,4,1,0,0,0],
      [0,0,1,1,5,5,1,1,5,5,1,1,0,0,0,0],
      [0,0,0,1,5,5,1,1,5,5,1,0,0,0,0,0],
      [0,0,0,1,5,5,1,1,5,5,1,0,0,0,0,0],
      [0,0,0,1,1,1,0,0,1,1,1,0,0,0,0,0]
    ],
    [
      [0,0,0,0,1,1,1,1,1,1,0,0,0,0,0,0],
      [0,0,0,1,2,2,2,2,2,2,1,0,0,0,0,0],
      [0,0,1,2,2,2,2,2,2,2,2,1,0,0,0,0],
      [0,0,1,2,2,3,3,3,3,2,2,1,0,0,0,0],
      [0,1,1,3,3,3,3,3,3,3,3,1,1,0,0,0],
      [0,1,4,1,1,1,1,1,1,1,1,4,1,0,0,0],
      [0,1,4,4,1,4,4,4,4,1,4,4,1,0,0,0],
      [0,0,1,4,4,4,4,4,4,4,4,1,0,0,0,0],
      [0,0,0,1,1,1,1,1,1,1,1,0,0,0,0,0],
      [0,0,1,5,2,2,3,3,2,2,5,1,0,0,0,0],
      [0,1,4,5,2,2,2,2,2,2,5,4,1,0,0,0],
      [0,1,4,1,2,2,2,2,2,2,1,4,1,0,0,0],
      [0,0,1,1,5,5,1,1,5,5,1,1,0,0,0,0],
      [0,0,0,1,5,5,1,1,1,1,1,0,0,0,0,0],
      [0,0,0,1,5,5,1,0,5,5,1,0,0,0,0,0],
      [0,0,0,1,1,1,0,0,1,1,1,0,0,0,0,0]
    ]
  ],
  up: [
    [
      [0,0,0,0,1,1,1,1,1,1,0,0,0,0,0,0],
      [0,0,0,1,2,2,2,2,2,2,1,0,0,0,0,0],
      [0,0,1,2,2,2,2,2,2,2,2,1,0,0,0,0],
      [0,0,1,2,2,2,2,2,2,2,2,1,0,0,0,0],
      [0,1,1,2,2,2,2,2,2,2,2,1,1,0,0,0],
      [0,1,1,1,1,1,1,1,1,1,1,1,1,0,0,0],
      [0,1,1,1,1,1,1,1,1,1,1,1,1,0,0,0],
      [0,0,1,1,1,1,1,1,1,1,1,1,0,0,0,0],
      [0,0,0,1,1,1,1,1,1,1,1,0,0,0,0,0],
      [0,0,1,5,2,2,2,2,2,2,5,1,0,0,0,0],
      [0,1,4,5,2,2,2,2,2,2,5,4,1,0,0,0],
      [0,1,4,1,2,2,2,2,2,2,1,4,1,0,0,0],
      [0,0,1,1,5,5,1,1,5,5,1,1,0,0,0,0],
      [0,0,0,1,5,5,1,1,5,5,1,0,0,0,0,0],
      [0,0,0,1,5,5,1,1,5,5,1,0,0,0,0,0],
      [0,0,0,1,1,1,0,0,1,1,1,0,0,0,0,0]
    ]
  ],
  left: [
    [
      [0,0,0,0,1,1,1,1,1,0,0,0,0,0,0,0],
      [0,0,0,1,2,2,2,2,2,1,0,0,0,0,0,0],
      [0,0,1,2,2,2,2,2,2,2,1,0,0,0,0,0],
      [0,0,1,3,3,3,2,2,2,2,1,0,0,0,0,0],
      [0,1,3,3,3,3,3,2,2,2,1,0,0,0,0,0],
      [0,1,4,1,1,1,3,3,2,2,1,0,0,0,0,0],
      [0,1,4,4,1,4,4,1,1,1,0,0,0,0,0,0],
      [0,0,1,4,4,4,4,1,0,0,0,0,0,0,0,0],
      [0,0,0,1,1,1,1,1,0,0,0,0,0,0,0,0],
      [0,0,1,5,2,2,2,1,0,0,0,0,0,0,0,0],
      [0,1,4,5,2,2,2,5,1,0,0,0,0,0,0,0],
      [0,0,1,1,5,5,5,1,0,0,0,0,0,0,0,0],
      [0,0,0,1,5,5,1,0,0,0,0,0,0,0,0,0],
      [0,0,0,1,5,5,1,0,0,0,0,0,0,0,0,0],
      [0,0,0,1,1,1,0,0,0,0,0,0,0,0,0,0]
    ]
  ],
  right: [
    [
      [0,0,0,0,0,1,1,1,1,1,0,0,0,0,0,0],
      [0,0,0,0,1,2,2,2,2,2,1,0,0,0,0,0],
      [0,0,0,1,2,2,2,2,2,2,2,1,0,0,0,0],
      [0,0,0,1,2,2,2,2,3,3,3,1,0,0,0,0],
      [0,0,0,1,2,2,2,3,3,3,3,3,1,0,0,0],
      [0,0,0,1,2,2,3,3,1,1,1,4,1,0,0,0],
      [0,0,0,0,1,1,1,4,4,1,4,4,1,0,0,0],
      [0,0,0,0,0,0,0,1,4,4,4,4,1,0,0,0],
      [0,0,0,0,0,0,0,1,1,1,1,1,0,0,0,0],
      [0,0,0,0,0,0,0,1,2,2,2,5,1,0,0,0],
      [0,0,0,0,0,0,1,5,2,2,2,5,4,1,0,0],
      [0,0,0,0,0,0,0,1,5,5,5,1,1,0,0,0],
      [0,0,0,0,0,0,0,0,1,5,5,1,0,0,0,0],
      [0,0,0,0,0,0,0,0,1,5,5,1,0,0,0,0],
      [0,0,0,0,0,0,0,0,0,1,1,1,0,0,0,0]
    ]
  ]
}};

const palette = {{
  1: "#111111", 2: "#e74c3c", 3: "#ffffff", 4: "#ffdbac", 5: "#2c3e50"
}};

function drawPlayer(screenX, screenY) {{
  let frames = spriteFrames[player.direction] || spriteFrames['down'];
  let currentMatrix = frames[player.animFrame % frames.length];

  const pixelSize = 1.8;
  const startX = screenX - (16 * pixelSize) / 2;
  const startY = screenY - (16 * pixelSize) / 2;

  for (let r = 0; r < 16; r++) {{
    for (let c = 0; c < 16; c++) {{
      let code = currentMatrix[r][c];
      if (code !== 0) {{
        ctx.fillStyle = palette[code];
        ctx.fillRect(startX + (c * pixelSize), startY + (r * pixelSize), pixelSize, pixelSize);
      }}
    }}
  }}
}}

// 장애물 지형 분석
function isWalkable(targetX, targetY) {{
  if (!mapLoaded) return true;
  if (targetX < 10 || targetX > mapImg.naturalWidth - 10 || targetY < 10 || targetY > mapImg.naturalHeight - 10) return false;

  try {{
    let pixel = offCtx.getImageData(Math.floor(targetX), Math.floor(targetY), 1, 1).data;
    let r = pixel[0], g = pixel[1], b = pixel[2];

    // 물 영역(파랑)
    if (b > 170 && r < 130) return false;
    // 암석 및 산악 영역
    if (r > 130 && g < 110 && b < 100) return false;

    return true;
  }} catch (e) {{
    return true;
  }}
}}

function update() {{
  let moveSpeed = keys['shift'] ? player.speed * 1.7 : player.speed;
  let nextX = player.x;
  let nextY = player.y;

  player.isMoving = false;

  if (keys['arrowup'] || keys['w']) {{
    nextY -= moveSpeed;
    player.direction = 'up';
    player.isMoving = true;
  }} else if (keys['arrowdown'] || keys['s']) {{
    nextY += moveSpeed;
    player.direction = 'down';
    player.isMoving = true;
  }} else if (keys['arrowleft'] || keys['a']) {{
    nextX -= moveSpeed;
    player.direction = 'left';
    player.isMoving = true;
  }} else if (keys['arrowright'] || keys['d']) {{
    nextX += moveSpeed;
    player.direction = 'right';
    player.isMoving = true;
  }}

  if (isWalkable(nextX, player.y)) player.x = nextX;
  if (isWalkable(player.x, nextY)) player.y = nextY;

  // 걷기 모션 프레임 업데이트
  if (player.isMoving) {{
    player.animTick++;
    if (player.animTick % 10 === 0) {{
      player.animFrame++;
    }}
  }} else {{
    player.animFrame = 0;
  }}

  checkLocation();
}}

function checkLocation() {{
  if (!mapLoaded) return;
  let nearLoc = null;

  for (let key in locations) {{
    let loc = locations[key];
    // 원본 이미지 픽셀 크기 비율 맞춤
    let targetX = (loc.x / 1000) * mapImg.naturalWidth;
    let targetY = (loc.y / 1000) * mapImg.naturalHeight;

    let dist = Math.hypot(player.x - targetX, player.y - targetY);
    if (dist < 45) {{
      nearLoc = {{ name: key, desc: loc.desc }};
      break;
    }}
  }}

  if (nearLoc) {{
    locTitle.innerText = `📍 ${{nearLoc.name}}`;
    locDesc.innerText = nearLoc.desc;
  }} else {{
    locTitle.innerText = `🌲 가라르 지방 야생 구역`;
    locDesc.innerText = `현재 좌표: (${{Math.round(player.x)}}, ${{Math.round(player.y)}}) - 탐험 진행 중`;
  }}
}}

function render() {{
  ctx.clearRect(0, 0, canvas.width, canvas.height);

  if (mapLoaded) {{
    // 원본 맵 뷰포트 크기에 맞춰 자연스러운 Zoom 비율 계산
    const zoomWidth = 500;
    const zoomHeight = 281;

    const cameraX = Math.max(0, Math.min(mapImg.naturalWidth - zoomWidth, player.x - zoomWidth / 2));
    const cameraY = Math.max(0, Math.min(mapImg.naturalHeight - zoomHeight, player.y - zoomHeight / 2));

    ctx.drawImage(
      mapImg,
      cameraX, cameraY, zoomWidth, zoomHeight,
      0, 0, canvas.width, canvas.height
    );

    // 거점 마커 표시
    for (let key in locations) {{
      let loc = locations[key];
      let targetX = (loc.x / 1000) * mapImg.naturalWidth;
      let targetY = (loc.y / 1000) * mapImg.naturalHeight;

      let screenX = ((targetX - cameraX) / zoomWidth) * canvas.width;
      let screenY = ((targetY - cameraY) / zoomHeight) * canvas.height;

      if (screenX >= 0 && screenX <= canvas.width && screenY >= 0 && screenY <= canvas.height) {{
        ctx.fillStyle = "rgba(241, 196, 15, 0.75)";
        ctx.beginPath();
        ctx.arc(screenX, screenY, 6, 0, Math.PI * 2);
        ctx.fill();
        ctx.strokeStyle = "#ffffff";
        ctx.lineWidth = 1.5;
        ctx.stroke();
      }}
    }}

    // 화면 중앙에 트레이너 렌더링
    const pScreenX = ((player.x - cameraX) / zoomWidth) * canvas.width;
    const pScreenY = ((player.y - cameraY) / zoomHeight) * canvas.height;
    drawPlayer(pScreenX, pScreenY);

  }} else {{
    ctx.fillStyle = "#1e272e";
    ctx.fillRect(0, 0, canvas.width, canvas.height);
    ctx.fillStyle = "#ffffff";
    ctx.font = "16px sans-serif";
    ctx.fillText("상단에서 보내주신 가라르 전체 맵 이미지를 업로드해 주세요!", 250, 270);
  }}
}}

function gameLoop() {{
  update();
  render();
  requestAnimationFrame(gameLoop);
}}

gameLoop();
</script>

</body>
</html>
"""

components.html(rpg_game_html, height=720)
