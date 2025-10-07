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
