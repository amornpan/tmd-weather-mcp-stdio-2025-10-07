# 🌍 คู่มือสร้าง MCP Server สำหรับข้อมูลแผ่นดินไหว TMD

คู่มือฉบับสมบูรณ์สำหรับการสร้าง MCP Server เพื่อดึงข้อมูลแผ่นดินไหวจาก Thai Meteorological Department (TMD) และเชื่อมต่อกับ Claude Desktop

---

## 📋 สารบัญ

1. [ข้อกำหนดเบื้องต้น](#ข้อกำหนดเบื้องต้น)
2. [ขั้นตอนที่ 1: สร้าง Environment](#ขั้นตอนที่-1-สร้าง-environment)
3. [ขั้นตอนที่ 2: สร้างโครงสร้างโปรเจค](#ขั้นตอนที่-2-สร้างโครงสร้างโปรเจค)
4. [ขั้นตอนที่ 3: สร้างไฟล์ Dependencies](#ขั้นตอนที่-3-สร้างไฟล์-dependencies)
5. [ขั้นตอนที่ 4: สร้าง MCP Server](#ขั้นตอนที่-4-สร้าง-mcp-server)
6. [ขั้นตอนที่ 5: ทดสอบ Server](#ขั้นตอนที่-5-ทดสอบ-server)
7. [ขั้นตอนที่ 6: เชื่อมต่อกับ Claude Desktop](#ขั้นตอนที่-6-เชื่อมต่อกับ-claude-desktop)
8. [การใช้งาน Tools](#การใช้งาน-tools)
9. [Troubleshooting](#troubleshooting)

---

## ข้อกำหนดเบื้องต้น

### Software ที่ต้องมี:
- ✅ **Anaconda** หรือ **Miniconda**
- ✅ **Claude Desktop** (ติดตั้งแล้ว)
- ✅ **Text Editor** (VS Code, Notepad++ หรืออื่นๆ)
- ✅ **Internet Connection** (สำหรับดึงข้อมูล TMD API)

### ความรู้พื้นฐาน:
- พื้นฐาน Python
- พื้นฐาน Command Line / Terminal
- พื้นฐาน JSON

---

## ขั้นตอนที่ 1: สร้าง Environment

### 1.1 เปิด Anaconda Prompt (หรือ Terminal)

**Windows:**
```bash
# ค้นหา "Anaconda Prompt" ใน Start Menu
```

**macOS/Linux:**
```bash
# เปิด Terminal
```

### 1.2 สร้าง Conda Environment

```bash
# สร้าง environment ใหม่ชื่อ mcp-tmd ด้วย Python 3.11
conda create -n mcp-tmd python=3.11 -y
```

**คำอธิบาย:**
- `conda create` = สร้าง environment ใหม่
- `-n mcp-tmd` = ตั้งชื่อว่า "mcp-tmd"
- `python=3.11` = ใช้ Python version 3.11
- `-y` = ยืนยันการติดตั้งอัตโนมัติ

### 1.3 Activate Environment

```bash
# Activate environment ที่สร้างไว้
conda activate mcp-tmd
```

**ผลลัพธ์ที่ได้:**
```bash
(mcp-tmd) C:\Users\YourName>
```
เห็น `(mcp-tmd)` ข้างหน้า = activate สำเร็จ

### 1.4 ตรวจสอบ Python Path (สำคัญมาก!)

```bash
# Windows
where python

# macOS/Linux
which python
```

**ผลลัพธ์ตัวอย่าง:**
```
C:\Users\Asus\anaconda3\envs\mcp-tmd\python.exe
```

**⚠️ บันทึก path นี้ไว้** - จะใช้ในขั้นตอน config Claude Desktop

---

## ขั้นตอนที่ 2: สร้างโครงสร้างโปรเจค

### 2.1 สร้างโฟลเดอร์โปรเจค

```bash
# สร้างโฟลเดอร์
mkdir C:\Users\YourName\tmd-weather-mcp

# เข้าไปในโฟลเดอร์
cd C:\Users\YourName\tmd-weather-mcp
```

**หมายเหตุ:** แทน `YourName` ด้วยชื่อผู้ใช้ของคุณ

### 2.2 โครงสร้างไฟล์ที่จะสร้าง

```
tmd-weather-mcp/
├── earthquake_server.py    # ไฟล์หลักของ MCP Server
├── requirements.txt         # Dependencies
├── README.md               # เอกสารคู่มือ
└── .gitignore              # Git ignore (ถ้าใช้ Git)
```

---

## ขั้นตอนที่ 3: สร้างไฟล์ Dependencies

### 3.1 สร้างไฟล์ `requirements.txt`

```bash
# สร้างไฟล์ (Windows)
type nul > requirements.txt

# สร้างไฟล์ (macOS/Linux)
touch requirements.txt
```

### 3.2 เปิดไฟล์และเพิ่มเนื้อหา

**ไฟล์: `requirements.txt`**
```txt
mcp>=1.2.0
httpx>=0.27.0
lxml>=5.0.0
```

**คำอธิบาย Libraries:**
- `mcp` = Framework สำหรับสร้าง MCP Server
- `httpx` = HTTP client สำหรับเรียก API
- `lxml` = Parser สำหรับ XML data

### 3.3 ติดตั้ง Dependencies

```bash
# ต้อง activate environment ก่อน (conda activate mcp-tmd)
pip install -r requirements.txt
```

**รอจนกว่าการติดตั้งเสร็จสมบูรณ์**

---

## ขั้นตอนที่ 4: สร้าง MCP Server

### 4.1 สร้างไฟล์ `earthquake_server.py`

```bash
# Windows
type nul > earthquake_server.py

# macOS/Linux
touch earthquake_server.py
```

### 4.2 เขียนโค้ด MCP Server

**ไฟล์: `earthquake_server.py`**

```python
from typing import Any
import httpx
import xml.etree.ElementTree as ET
from mcp.server.fastmcp import FastMCP

# Initialize FastMCP server
mcp = FastMCP("tmd-earthquake")

# Constants
TMD_API_URL = "https://data.tmd.go.th/api/DailySeismicEvent/v1/?uid=api&ukey=api12345"
USER_AGENT = "TMD-Earthquake-MCP/1.0"

# Cache for API data
_cache = {
    "data": None,
    "timestamp": None
}

async def fetch_earthquake_data() -> list[dict[str, Any]]:
    """Fetch and parse earthquake data from TMD API."""
    import time
    
    # Check cache (valid for 1 hour)
    if _cache["data"] and _cache["timestamp"]:
        if time.time() - _cache["timestamp"] < 3600:
            return _cache["data"]
    
    headers = {
        "User-Agent": USER_AGENT,
        "Accept": "application/xml"
    }
    
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(TMD_API_URL, headers=headers, timeout=30.0)
            response.raise_for_status()
            
            # Parse XML
            root = ET.fromstring(response.content)
            
            earthquakes = []
            for eq in root.findall('.//DailyEarthquakes'):
                earthquake = {
                    'origin_thai': eq.findtext('OriginThai', 'N/A'),
                    'datetime_utc': eq.findtext('DateTimeUTC', 'N/A'),
                    'datetime_thai': eq.findtext('DateTimeThai', 'N/A'),
                    'depth': eq.findtext('Depth', 'N/A'),
                    'magnitude': eq.findtext('Magnitude', 'N/A'),
                    'latitude': eq.findtext('Latitude', 'N/A'),
                    'longitude': eq.findtext('Longitude', 'N/A'),
                    'title_thai': eq.findtext('TitleThai', 'N/A')
                }
                earthquakes.append(earthquake)
            
            # Update cache
            _cache["data"] = earthquakes
            _cache["timestamp"] = time.time()
            
            return earthquakes
            
        except Exception as e:
            raise Exception(f"Failed to fetch earthquake data: {str(e)}")

def format_earthquake(eq: dict[str, Any]) -> str:
    """Format earthquake data for display."""
    return f"""
📍 **สถานที่**: {eq['origin_thai']}
⏰ **เวลา (ไทย)**: {eq['datetime_thai']}
📊 **ขนาด**: {eq['magnitude']} ริกเตอร์
📏 **ความลึก**: {eq['depth']} กม.
🌐 **พิกัด**: {eq['latitude']}, {eq['longitude']}
---"""

@mcp.tool()
async def get_recent_earthquakes(limit: int = 10) -> str:
    """Get recent earthquake events.
    
    Args:
        limit: Maximum number of earthquakes to return (default: 10)
    """
    try:
        earthquakes = await fetch_earthquake_data()
        
        if not earthquakes:
            return "ไม่พบข้อมูลแผ่นดินไหวในขณะนี้"
        
        # Limit results
        limited = earthquakes[:limit]
        
        result = f"🌍 **แผ่นดินไหวล่าสุด ({len(limited)} รายการ)**\n\n"
        for eq in limited:
            result += format_earthquake(eq)
        
        return result
        
    except Exception as e:
        return f"❌ เกิดข้อผิดพลาด: {str(e)}"

@mcp.tool()
async def get_earthquakes_by_location(location_keyword: str) -> str:
    """Get earthquakes filtered by location.
    
    Args:
        location_keyword: Keyword to search in location (Thai or English)
    """
    try:
        earthquakes = await fetch_earthquake_data()
        
        # Filter by location
        filtered = [
            eq for eq in earthquakes 
            if location_keyword.lower() in eq['origin_thai'].lower()
        ]
        
        if not filtered:
            return f"ไม่พบแผ่นดินไหวในสถานที่ที่มีคำว่า '{location_keyword}'"
        
        result = f"🌍 **แผ่นดินไหวในพื้นที่: {location_keyword}** ({len(filtered)} รายการ)\n\n"
        for eq in filtered:
            result += format_earthquake(eq)
        
        return result
        
    except Exception as e:
        return f"❌ เกิดข้อผิดพลาด: {str(e)}"

@mcp.tool()
async def get_earthquakes_by_magnitude(
    min_magnitude: float,
    max_magnitude: float = None
) -> str:
    """Get earthquakes filtered by magnitude.
    
    Args:
        min_magnitude: Minimum magnitude (Richter scale)
        max_magnitude: Maximum magnitude (optional)
    """
    try:
        earthquakes = await fetch_earthquake_data()
        
        # Filter by magnitude
        filtered = []
        for eq in earthquakes:
            try:
                mag = float(eq['magnitude'])
                if mag >= min_magnitude:
                    if max_magnitude is None or mag <= max_magnitude:
                        filtered.append(eq)
            except ValueError:
                continue
        
        if not filtered:
            mag_range = f"{min_magnitude}" + (f"-{max_magnitude}" if max_magnitude else "+")
            return f"ไม่พบแผ่นดินไหวที่มีขนาด {mag_range} ริกเตอร์"
        
        mag_range = f"{min_magnitude}" + (f"-{max_magnitude}" if max_magnitude else "+")
        result = f"🌍 **แผ่นดินไหวขนาด {mag_range} ริกเตอร์** ({len(filtered)} รายการ)\n\n"
        for eq in filtered:
            result += format_earthquake(eq)
        
        return result
        
    except Exception as e:
        return f"❌ เกิดข้อผิดพลาด: {str(e)}"

@mcp.tool()
async def get_earthquake_statistics() -> str:
    """Get statistical summary of earthquake data."""
    try:
        earthquakes = await fetch_earthquake_data()
        
        if not earthquakes:
            return "ไม่พบข้อมูลแผ่นดินไหวในขณะนี้"
        
        # Calculate statistics
        magnitudes = []
        depths = []
        locations = {}
        
        for eq in earthquakes:
            try:
                mag = float(eq['magnitude'])
                magnitudes.append(mag)
            except ValueError:
                pass
            
            try:
                depth = float(eq['depth'])
                depths.append(depth)
            except ValueError:
                pass
            
            location = eq['origin_thai']
            locations[location] = locations.get(location, 0) + 1
        
        # Statistics
        total = len(earthquakes)
        avg_mag = sum(magnitudes) / len(magnitudes) if magnitudes else 0
        max_mag = max(magnitudes) if magnitudes else 0
        min_mag = min(magnitudes) if magnitudes else 0
        avg_depth = sum(depths) / len(depths) if depths else 0
        
        # Most frequent location
        most_common = max(locations.items(), key=lambda x: x[1]) if locations else ("N/A", 0)
        
        result = f"""📊 **สถิติแผ่นดินไหว**

📈 **จำนวนทั้งหมด**: {total} ครั้ง

🔢 **ขนาด (ริกเตอร์)**:
   • เฉลี่ย: {avg_mag:.2f}
   • สูงสุด: {max_mag:.2f}
   • ต่ำสุด: {min_mag:.2f}

📏 **ความลึกเฉลี่ย**: {avg_depth:.2f} กม.

🏆 **พื้นที่ที่พบบ่อยที่สุด**: {most_common[0]} ({most_common[1]} ครั้ง)
"""
        
        return result
        
    except Exception as e:
        return f"❌ เกิดข้อผิดพลาด: {str(e)}"

if __name__ == "__main__":
    # Run the server
    mcp.run(transport='stdio')
```

### 4.3 โครงสร้างโค้ดอธิบาย

**ส่วนสำคัญของโค้ด:**

1. **Import Libraries**
   ```python
   from mcp.server.fastmcp import FastMCP
   import httpx
   import xml.etree.ElementTree as ET
   ```

2. **สร้าง MCP Server Instance**
   ```python
   mcp = FastMCP("tmd-earthquake")
   ```

3. **Function ดึงข้อมูล API**
   ```python
   async def fetch_earthquake_data() -> list[dict[str, Any]]:
   ```
   - ดึงข้อมูลจาก TMD API
   - Parse XML response
   - Cache ข้อมูล 1 ชั่วโมง

4. **MCP Tools (4 ตัว)**
   - `@mcp.tool()` = Decorator สำหรับสร้าง tool
   - แต่ละ tool จะมี docstring อธิบาย parameters

5. **Run Server**
   ```python
   if __name__ == "__main__":
       mcp.run(transport='stdio')
   ```

---

## ขั้นตอนที่ 5: ทดสอบ Server

### 5.1 รัน Server แบบ Standalone

```bash
# ต้อง activate environment (conda activate mcp-tmd)
cd C:\Users\YourName\tmd-weather-mcp
python earthquake_server.py
```

**ผลลัพธ์ที่ได้:**
```
Server running with stdio transport
Waiting for input...
```

### 5.2 ทดสอบด้วย MCP Inspector

```bash
# ติดตั้ง MCP Inspector
npx @modelcontextprotocol/inspector python earthquake_server.py
```

**เปิด Browser:**
- ไปที่ `http://localhost:5173`
- ทดสอบเรียก tools ต่างๆ

### 5.3 ตรวจสอบว่า Server ทำงานได้

**ไม่มี Error:**
- ✅ Server start ได้
- ✅ Tools ทั้ง 4 ปรากฏใน Inspector
- ✅ เรียก tool แล้วได้ผลลัพธ์

**มี Error:**
- ❌ ตรวจสอบ Python path
- ❌ ตรวจสอบว่า activate environment แล้ว
- ❌ ตรวจสอบ dependencies ติดตั้งครบ

---

## ขั้นตอนที่ 6: เชื่อมต่อกับ Claude Desktop

### 6.1 หา Config File ของ Claude Desktop

**Windows:**
```
%APPDATA%\Claude\claude_desktop_config.json
```

**Path เต็ม:**
```
C:\Users\YourName\AppData\Roaming\Claude\claude_desktop_config.json
```

**macOS:**
```
~/Library/Application Support/Claude/claude_desktop_config.json
```

**Linux:**
```
~/.config/Claude/claude_desktop_config.json
```

### 6.2 เปิดไฟล์ Config

**Windows - ใช้ Command:**
```bash
notepad %APPDATA%\Claude\claude_desktop_config.json
```

**หรือเปิด File Explorer:**
1. กด `Win + R`
2. พิมพ์: `%APPDATA%\Claude`
3. เปิดไฟล์ `claude_desktop_config.json`

### 6.3 แก้ไขไฟล์ Config

**⚠️ สำคัญมาก: ใช้ Double Backslash (`\\`) ใน Windows path**

**ไฟล์: `claude_desktop_config.json`**

```json
{
  "mcpServers": {
    "tmd-earthquake": {
      "command": "C:\\Users\\Asus\\anaconda3\\envs\\mcp-tmd\\python.exe",
      "args": [
        "C:\\Users\\Asus\\tmd-weather-mcp\\earthquake_server.py"
      ]
    }
  }
}
```

**แทนที่:**
- `C:\\Users\\Asus\\anaconda3\\envs\\mcp-tmd\\python.exe`
  - ด้วย Python path ที่ได้จากคำสั่ง `where python`
  - **เปลี่ยน `\` เป็น `\\` ทุกตัว**

- `C:\\Users\\Asus\\tmd-weather-mcp\\earthquake_server.py`
  - ด้วย path ของไฟล์ `earthquake_server.py`
  - **เปลี่ยน `\` เป็น `\\` ทุกตัว**

### 6.4 ตัวอย่าง Config ที่ถูกต้อง

```json
{
  "mcpServers": {
    "tmd-earthquake": {
      "command": "C:\\Users\\Somchai\\anaconda3\\envs\\mcp-tmd\\python.exe",
      "args": [
        "C:\\Users\\Somchai\\Documents\\tmd-weather-mcp\\earthquake_server.py"
      ]
    }
  }
}
```

### 6.5 Restart Claude Desktop

1. **ปิด Claude Desktop สนิท**
   - คลิกขวาที่ taskbar → Quit
   - หรือ Alt+F4

2. **เปิด Claude Desktop ใหม่**

3. **ตรวจสอบว่า Server เชื่อมต่อแล้ว**
   - ดูที่มุมล่างขวา
   - ต้องเห็นไอคอน 🔧 หรือชื่อ server

---

## การใช้งาน Tools

### Tool 1: get_recent_earthquakes

**คำสั่งตัวอย่าง:**
```
แผ่นดินไหวล่าสุด 5 รายการ
แสดงแผ่นดินไหววันนี้
มีแผ่นดินไหวที่ไหนบ้าง
```

**Parameters:**
- `limit` (int): จำนวนรายการ (default: 10)

**Output:**
```
🌍 แผ่นดินไหวล่าสุด (5 รายการ)

📍 สถานที่: มณฑลยูนนาน, ประเทศจีน
⏰ เวลา (ไทย): 2025-10-07 12:11:21
📊 ขนาด: 4.4 ริกเตอร์
📏 ความลึก: 10 กม.
🌐 พิกัด: 23.6170000, 100.6530000
---
...
```

---

### Tool 2: get_earthquakes_by_location

**คำสั่งตัวอย่าง:**
```
แผ่นดินไหวในจีน
แผ่นดินไหวที่เวียดนาม
หาแผ่นดินไหวที่มีคำว่า "ยูนนาน"
```

**Parameters:**
- `location_keyword` (str): คำค้นหาสถานที่

**Output:**
```
🌍 แผ่นดินไหวในพื้นที่: จีน (3 รายการ)

📍 สถานที่: มณฑลยูนนาน, ประเทศจีน
...
```

---

### Tool 3: get_earthquakes_by_magnitude

**คำสั่งตัวอย่าง:**
```
แผ่นดินไหวขนาดมากกว่า 5 ริกเตอร์
หาแผ่นดินไหวขนาด 4-6 ริกเตอร์
แผ่นดินไหวที่รุนแรง
```

**Parameters:**
- `min_magnitude` (float): ขนาดต่ำสุด
- `max_magnitude` (float, optional): ขนาดสูงสุด

**Output:**
```
🌍 แผ่นดินไหวขนาด 5+ ริกเตอร์ (2 รายการ)

📍 สถานที่: ...
📊 ขนาด: 5.2 ริกเตอร์
...
```

---

### Tool 4: get_earthquake_statistics

**คำสั่งตัวอย่าง:**
```
สรุปสถิติแผ่นดินไหว
แผ่นดินไหวเกิดที่ไหนบ่อยที่สุด
ค่าเฉลี่ยขนาดแผ่นดินไหว
```

**Parameters:**
- ไม่มี parameters

**Output:**
```
📊 สถิติแผ่นดินไหว

📈 จำนวนทั้งหมด: 45 ครั้ง

🔢 ขนาด (ริกเตอร์):
   • เฉลี่ย: 3.85
   • สูงสุด: 5.2
   • ต่ำสุด: 2.1

📏 ความลึกเฉลี่ย: 8.50 กม.

🏆 พื้นที่ที่พบบ่อยที่สุด: มณฑลยูนนาน, ประเทศจีน (15 ครั้ง)
```

---

## Troubleshooting

### ❌ ปัญหา: ModuleNotFoundError: No module named 'mcp'

**สาเหตุ:**
- ไม่ได้ activate conda environment
- ติดตั้ง dependencies ไม่ครบ

**วิธีแก้:**
```bash
# Activate environment
conda activate mcp-tmd

# ติดตั้ง dependencies ใหม่
pip install -r requirements.txt
```

---

### ❌ ปัญหา: Claude Desktop ไม่เห็น Server

**สาเหตุ:**
- Python path ไม่ถูกต้อง
- Config JSON มี syntax error
- ไม่ได้ใช้ double backslash

**วิธีแก้:**

1. **ตรวจสอบ Python Path:**
```bash
conda activate mcp-tmd
where python
```
บันทึก path ที่ได้แล้วใส่ใน config

2. **ตรวจสอบ JSON Syntax:**
- ใช้ `\\` แทน `\`
- ครบ comma และ quotes
- ใช้ JSON validator ตรวจสอบ

3. **ตรวจสอบ Path ไฟล์:**
```bash
# ตรวจสอบว่าไฟล์มีอยู่จริง
dir C:\Users\YourName\tmd-weather-mcp\earthquake_server.py
```

4. **Restart Claude Desktop สนิท**

---

### ❌ ปัญหา: Server Error / Connection Timeout

**สาเหตุ:**
- TMD API ไม่ตอบสนอง
- Internet connection มีปัญหา
- Firewall block request

**วิธีแก้:**

1. **ทดสอบเรียก API ด้วย Browser:**
```
https://data.tmd.go.th/api/DailySeismicEvent/v1/?uid=api&ukey=api12345
```

2. **ตรวจสอบ Internet:**
```bash
ping google.com
```

3. **ลองใหม่หลังจากรอสักครู่**

---

### ❌ ปัญหา: XML Parsing Error

**สาเหตุ:**
- API ส่งข้อมูล format ผิด
- XML structure เปลี่ยน

**วิธีแก้:**

1. **ดู raw response:**
```python
# เพิ่มใน fetch_earthquake_data()
print("Response:", response.text[:500])
```

2. **ตรวจสอบ XML structure:**
- ใช้ XML viewer
- ตรวจสอบ element names

---

### ❌ ปัญหา: Cache ไม่ทำงาน

**สาเหตุ:**
- Server restart
- Cache expired (>1 ชั่วโมง)

**วิธีแก้:**
- รอให้ cache rebuild (ครั้งแรกช้า)
- หรือเปลี่ยน cache duration:
```python
if time.time() - _cache["timestamp"] < 7200:  # 2 hours
```

---

### ❌ ปัญหา: Unicode Error (ข้อความไทยแสดงผิด)

**สาเหตุ:**
- Encoding issues

**วิธีแก้:**
```python
# เพิ่มที่ต้นไฟล์
# -*- coding: utf-8 -*-
```

---

## 📚 ความรู้เพิ่มเติม

### เกี่ยวกับ MCP (Model Context Protocol)

**MCP คืออะไร?**
- Protocol สำหรับเชื่อมต่อ AI models กับ external data
- สร้างโดย Anthropic
- ใช้สำหรับขยาย capabilities ของ Claude

**Architecture:**
```
Claude Desktop <--> MCP Server <--> External API/Data
```

**ข้อดีของ MCP:**
- ✅ Standardized interface
- ✅ Type-safe
- ✅ Easy to maintain
- ✅ Reusable across projects

---

### เกี่ยวกับ TMD API

**Thai Meteorological Department API:**
- URL: https://data.tmd.go.th
- Format: XML
- Update: Daily
- Coverage: Regional & Global earthquakes

**Data Fields:**
- `OriginThai`: สถานที่เกิดเหตุ (ภาษาไทย)
- `DateTimeThai`: วันเวลา (เวลาไทย)
- `Magnitude`: ขนาด (ริกเตอร์)
- `Depth`: ความลึก (กิโลเมตร)
- `Latitude`, `Longitude`: พิกัด

---

### Tips & Best Practices

**1. Cache Strategy:**
```python
# ปรับ cache duration ตามความต้องการ
cache_duration = 3600  # 1 hour (seconds)
```

**2. Error Handling:**
```python
# จัดการ error ให้ครบถ้วน
try:
    # API call
except httpx.TimeoutException:
    return "API timeout, please try again"
except Exception as e:
    return f"Error: {str(e)}"
```

**3. Rate Limiting:**
```python
# เพิ่ม rate limit ถ้าจำเป็น
import time
import asyncio

last_call = 0
MIN_INTERVAL = 1.0  # seconds

async def rate_limited_fetch():
    global last_call
    current = time.time()
    if current - last_call < MIN_INTERVAL:
        await asyncio.sleep(MIN_INTERVAL - (current - last_call))
    last_call = time.time()
    # ... fetch data
```

**4. Logging:**
```python
# เพิ่ม logging สำหรับ debug
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

logger.info(f"Fetched {len(earthquakes)} earthquakes")
```

---

## 🚀 การพัฒนาต่อยอด

### เพิ่ม Features ใหม่:

**1. Filter by Date Range:**
```python
@mcp.tool()
async def get_earthquakes_by_date(start_date: str, end_date: str):
    """Filter earthquakes by date range"""
    # Implementation
```

**2. Export to CSV:**
```python
@mcp.tool()
async def export_earthquakes_csv(filename: str):
    """Export earthquake data to CSV file"""
    # Implementation
```

**3. Alert System:**
```python
@mcp.tool()
async def setup_magnitude_alert(threshold: float):
    """Alert when earthquake exceeds magnitude threshold"""
    # Implementation
```

**4. Visualization:**
```python
@mcp.tool()
async def generate_earthquake_map():
    """Generate map visualization of earthquakes"""
    # Implementation using matplotlib/folium
```

---

### เชื่อมต่อ Data Sources อื่น:

**USGS (US Geological Survey):**
```python
USGS_API = "https://earthquake.usgs.gov/fdsnws/event/1/query"
```

**EMSC (European-Mediterranean Seismological Centre):**
```python
EMSC_API = "https://www.seismicportal.eu/fdsnws/event/1/query"
```

---

## 📖 Resources

**Documentation:**
- MCP Docs: https://modelcontextprotocol.io
- FastMCP: https://github.com/jlowin/fastmcp
- TMD Data: https://data.tmd.go.th

**Community:**
- MCP Discord
- Anthropic Community Forum

**Tools:**
- MCP Inspector: `npx @modelcontextprotocol/inspector`
- Python Debugger: `pdb`

---

## ✅ Checklist

ก่อน Deploy:
- [ ] ทดสอบทุก tool แล้ว
- [ ] Error handling ครบถ้วน
- [ ] Cache ทำงานถูกต้อง
- [ ] Config file ถูกต้อง
- [ ] Documentation ครบถ้วน

ก่อนใช้งานจริง:
- [ ] ทดสอบกับ Claude Desktop
- [ ] ตรวจสอบ API rate limit
- [ ] Backup config files
- [ ] จดบันทึก Python path

---

## 🎯 สรุป

คุณได้เรียนรู้:
1. ✅ สร้าง MCP Server ตั้งแต่เริ่มต้น
2. ✅ เชื่อมต่อกับ External API (TMD)
3. ✅ สร้าง Tools 4 ตัว
4. ✅ เชื่อมต่อกับ Claude Desktop
5. ✅ Handle errors และ caching
6. ✅ Troubleshooting ปัญหาต่างๆ

**ขั้นตอนถัดไป:**
- ลองใช้งานจริง
- ปรับแต่งตามความต้องการ
- พัฒนา features เพิ่มเติม
- แชร์ให้เพื่อนๆ ใช้

---

**Happy Coding! 🎉**

*คู่มือนี้สร้างสำหรับ MCP Server: TMD Earthquake Data*
*Version: 1.0 | Updated: October 2025*