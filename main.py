import asyncio
import random
from playwright.async_api import async_playwright
from datetime import datetime
import os
from dataclasses import dataclass
from typing import Optional
from rich.console import Console
from rich.table import Table
from rich.live import Live
from rich.panel import Panel
from rich.layout import Layout
from rich import box

AUTH = 'brd-customer-hl_8851c2d8-zone-scraping_browser1-country-lv:wchlhl4535t6'
SBR_WS_CDP = f'wss://{AUTH}@brd.superproxy.io:9222'

# List of URLs to visit
URLS = [
    'https://t.co/mR4YvWf1W6',
    'https://t.co/NM8Y2ms1Vs',
    'https://t.co/BF90bWRKwO',
    'https://t.co/EImCJ4QJdS',
    'https://t.co/bNzpVCTUXi',
    'https://t.co/9IxVN1LIho',
    'https://t.co/B9VuvWAtOA',
    'https://t.co/90K5Ul5RqK',
    'https://t.co/RFCcCcffAG',
    'https://t.co/4LTws1b8At',
    'https://t.co/GZE03qgyBQ',
    'https://t.co/MmRV5ggCyu',
    'https://t.co/vve23xaAWP',
    'https://t.co/CDT8RoDQ8r',
    'https://t.co/2ZN0wcbWZQ',
    'https://t.co/jXb7P8wJ4v',
    'https://t.co/RYWqpwyvhQ',
    'https://t.co/AAkL8rkXfV',
    'https://t.co/m3etTZhX32'
]

@dataclass
class InstanceStats:
    instance_id: int
    status: str = "Initializing"
    current_url: str = "N/A"
    cycles_completed: int = 0
    total_clicks: int = 0
    total_errors: int = 0
    last_error: Optional[str] = None
    start_time: Optional[datetime] = None
    last_activity: str = "Starting..."
    
    def __post_init__(self):
        if self.start_time is None:
            self.start_time = datetime.now()

# Global stats storage
instance_stats = {}
total_cycles = 0


async def humanized_mouse_movement(page, start_x, start_y, end_x, end_y, steps=None):
    """
    Move mouse in a curved, human-like path from start to end position
    """
    if steps is None:
        # Random number of steps for variation
        steps = random.randint(15, 30)
    
    # Add some randomness to the curve
    curve_intensity = random.uniform(0.1, 0.3)
    
    for i in range(steps + 1):
        t = i / steps
        
        # Ease in-out for more natural movement
        ease_t = t * t * (3.0 - 2.0 * t)
        
        # Add bezier curve effect
        control_offset_x = random.uniform(-100, 100) * curve_intensity
        control_offset_y = random.uniform(-100, 100) * curve_intensity
        
        # Quadratic bezier curve
        x = (1 - ease_t) * (1 - ease_t) * start_x + 2 * (1 - ease_t) * ease_t * (start_x + (end_x - start_x) / 2 + control_offset_x) + ease_t * ease_t * end_x
        y = (1 - ease_t) * (1 - ease_t) * start_y + 2 * (1 - ease_t) * ease_t * (start_y + (end_y - start_y) / 2 + control_offset_y) + ease_t * ease_t * end_y
        
        # Add small random jitter
        jitter_x = random.uniform(-2, 2)
        jitter_y = random.uniform(-2, 2)
        
        await page.mouse.move(x + jitter_x, y + jitter_y)
        
        # Variable delay between movements
        await asyncio.sleep(random.uniform(0.005, 0.02))


async def random_mouse_movements(page, duration_seconds, viewport_width, viewport_height):
    """
    Perform random mouse movements across the page for a specified duration
    """
    start_time = asyncio.get_event_loop().time()
    current_x = random.randint(100, viewport_width - 100)
    current_y = random.randint(100, viewport_height - 100)
    
    while (asyncio.get_event_loop().time() - start_time) < duration_seconds:
        # Random target position
        target_x = random.randint(50, viewport_width - 50)
        target_y = random.randint(50, viewport_height - 50)
        
        # Move to target
        await humanized_mouse_movement(page, current_x, current_y, target_x, target_y)
        
        current_x = target_x
        current_y = target_y
        
        # Random pause at position
        await asyncio.sleep(random.uniform(0.3, 1.5))
        
        # Occasionally scroll
        if random.random() < 0.3:
            scroll_amount = random.randint(-300, 300)
            await page.mouse.wheel(0, scroll_amount)
            await asyncio.sleep(random.uniform(0.2, 0.8))


async def try_click_random_element(page, viewport_width, viewport_height, instance_id):
    """
    Attempt to find and click a random clickable element (link or button)
    Returns True if clicked, False otherwise
    """
    try:
        # Get all clickable elements
        clickable_elements = await page.query_selector_all('a, button, [role="button"], [onclick]')
        
        if not clickable_elements:
            return False
        
        # Filter visible elements
        visible_elements = []
        for element in clickable_elements:
            try:
                box = await element.bounding_box()
                is_visible = await element.is_visible()
                if box and is_visible and box['y'] < viewport_height * 2:  # Include some off-screen elements
                    visible_elements.append((element, box))
            except:
                continue
        
        if not visible_elements:
            return False
        
        # Select random element
        element, box = random.choice(visible_elements)
        
        # Scroll element into view if needed
        await element.scroll_into_view_if_needed()
        await asyncio.sleep(random.uniform(0.3, 0.7))
        
        # Get updated bounding box after scroll
        box = await element.bounding_box()
        if not box:
            return False
        
        # Calculate click position (with some randomness within the element)
        click_x = box['x'] + box['width'] * random.uniform(0.3, 0.7)
        click_y = box['y'] + box['height'] * random.uniform(0.3, 0.7)
        
        # Get current mouse position (approximate)
        current_x = random.randint(100, viewport_width - 100)
        current_y = random.randint(100, viewport_height - 100)
        
        # Move mouse to element
        await humanized_mouse_movement(page, current_x, current_y, click_x, click_y)
        
        # Small pause before click (human-like hesitation)
        await asyncio.sleep(random.uniform(0.1, 0.4))
        
        # Click
        await page.mouse.click(click_x, click_y)
        
        # Update stats
        instance_stats[instance_id].total_clicks += 1
        instance_stats[instance_id].last_activity = "Clicked element"
        
        return True
        
    except Exception as e:
        return False


async def interact_with_page(page, min_duration, max_duration, instance_id, click_probability=0.4):
    """
    Interact with a page for a random duration with mouse movements and optional clicks
    """
    viewport_size = page.viewport_size
    viewport_width = viewport_size['width']
    viewport_height = viewport_size['height']
    
    duration = random.randint(min_duration, max_duration)
    instance_stats[instance_id].last_activity = f"Interacting ({duration}s)"
    
    elapsed = 0
    
    while elapsed < duration:
        # Decide whether to click something
        should_click = random.random() < click_probability
        
        if should_click:
            instance_stats[instance_id].last_activity = "Searching for element"
            clicked = await try_click_random_element(page, viewport_width, viewport_height, instance_id)
            
            if clicked:
                # Wait for potential navigation or page changes
                await asyncio.sleep(random.uniform(0.5, 1.5))
                
                # Check if we're on a new page
                try:
                    # If click opened new page, interact briefly with it
                    await asyncio.sleep(random.uniform(0.5, 1.0))
                    
                    # Brief interaction on potentially new content
                    interaction_time = random.randint(5, 15)
                    instance_stats[instance_id].last_activity = "Mouse movements"
                    await random_mouse_movements(page, interaction_time, viewport_width, viewport_height)
                    elapsed += interaction_time + 2
                    
                except Exception as e:
                    pass
            else:
                # If no click happened, just do mouse movements
                movement_time = random.randint(3, 8)
                instance_stats[instance_id].last_activity = "Mouse movements"
                await random_mouse_movements(page, movement_time, viewport_width, viewport_height)
                elapsed += movement_time
        else:
            # Just mouse movements
            movement_time = random.randint(3, 8)
            instance_stats[instance_id].last_activity = "Mouse movements"
            await random_mouse_movements(page, movement_time, viewport_width, viewport_height)
            elapsed += movement_time
        
        # Add some scroll actions
        if random.random() < 0.5:
            instance_stats[instance_id].last_activity = "Scrolling"
            scroll_amount = random.randint(-500, 500)
            await page.mouse.wheel(0, scroll_amount)
            await asyncio.sleep(random.uniform(0.3, 1.0))
            elapsed += 0.5


async def run_single_cycle(pw, instance_id):
    """Run a single browser cycle for an instance"""
    browser = None
    try:
        instance_stats[instance_id].status = "Connecting"
        instance_stats[instance_id].last_activity = "Connecting to browser"
        
        browser = await pw.chromium.connect_over_cdp(SBR_WS_CDP)
        
        page = await browser.new_page()
        
        # Block images, videos, and audio to save bandwidth (undetectable method)
        async def block_media(route, request):
            """Block media resources while appearing normal to the website"""
            resource_type = request.resource_type
            url = request.url.lower()
            
            # Block based on resource type
            if resource_type in ['image', 'media', 'font']:
                await route.abort()
                return
            
            # Block based on file extension
            blocked_extensions = [
                '.jpg', '.jpeg', '.png', '.gif', '.webp', '.bmp', '.svg', '.ico',
                '.mp4', '.webm', '.ogg', '.mp3', '.wav', '.flac', '.aac', '.m4a',
                '.avi', '.mov', '.wmv', '.flv', '.mkv', '.m4v',
                '.woff', '.woff2', '.ttf', '.eot', '.otf'
            ]
            
            if any(url.endswith(ext) for ext in blocked_extensions):
                await route.abort()
                return
            
            # Allow all other requests
            await route.continue_()
        
        # Enable request interception
        await page.route('**/*', block_media)
        
        # Select random URL
        selected_url = random.choice(URLS)
        instance_stats[instance_id].current_url = selected_url
        instance_stats[instance_id].status = "Loading"
        instance_stats[instance_id].last_activity = f"Loading {selected_url}"
        
        # Navigate to the page
        await page.goto(selected_url, wait_until='load', timeout=80000)
        
        instance_stats[instance_id].status = "Active"
        instance_stats[instance_id].last_activity = "Page loaded"
        
        # Wait a bit for any dynamic content
        await asyncio.sleep(random.uniform(1.5, 3.0))
        
        # Interact with the main page (10-60 seconds)
        await interact_with_page(page, min_duration=10, max_duration=60, instance_id=instance_id, click_probability=1.0)
        
        instance_stats[instance_id].cycles_completed += 1
        total_cycles += 1
        instance_stats[instance_id].last_activity = "Cycle complete"
        
    except Exception as e:
        instance_stats[instance_id].status = "Error"
        instance_stats[instance_id].total_errors += 1
        error_msg = str(e)[:50]  # Truncate long errors
        instance_stats[instance_id].last_error = error_msg
        instance_stats[instance_id].last_activity = f"Error: {error_msg}"
    
    finally:
        if browser:
            try:
                instance_stats[instance_id].last_activity = "Closing browser"
                await browser.close()
            except:
                pass


async def run_instance_loop(instance_id, playwright):
    """Run infinite loop for a single instance"""
    instance_stats[instance_id] = InstanceStats(instance_id=instance_id)
    
    while True:
        try:
            await run_single_cycle(playwright, instance_id)
            # Small delay between cycles
            await asyncio.sleep(random.uniform(1, 3))
        except Exception as e:
            instance_stats[instance_id].total_errors += 1
            instance_stats[instance_id].status = "Restarting"
            await asyncio.sleep(2)


def generate_status_table():
    """Generate a rich table with instance statistics"""
    table = Table(
        title="🌐 Multi-Instance Browser Automation Status",
        box=box.ROUNDED,
        show_header=True,
        header_style="bold magenta",
        title_style="bold cyan",
        border_style="bright_blue",
    )
    
    table.add_column("ID", style="cyan", justify="center", width=4)
    table.add_column("Status", style="bold", justify="center", width=12)
    table.add_column("URL", style="blue", width=20)
    table.add_column("Cycles", style="green", justify="center", width=8)
    table.add_column("Clicks", style="yellow", justify="center", width=8)
    table.add_column("Errors", style="red", justify="center", width=8)
    table.add_column("Uptime", style="magenta", justify="center", width=10)
    table.add_column("Last Activity", style="white", width=25)
    
    for instance_id in sorted(instance_stats.keys()):
        stats = instance_stats[instance_id]
        
        # Calculate uptime
        if stats.start_time:
            uptime = datetime.now() - stats.start_time
            uptime_str = f"{uptime.seconds // 3600}h {(uptime.seconds % 3600) // 60}m"
        else:
            uptime_str = "0h 0m"
        
        # Color code status
        status_style = {
            "Initializing": "yellow",
            "Connecting": "cyan",
            "Loading": "blue",
            "Active": "green",
            "Error": "red",
            "Restarting": "orange1",
        }.get(stats.status, "white")
        
        # Truncate URL for display
        url_display = stats.current_url.replace("https://t.co/", "t.co/") if stats.current_url != "N/A" else "N/A"
        
        # Truncate last activity
        activity = stats.last_activity[:23] + "..." if len(stats.last_activity) > 23 else stats.last_activity
        
        table.add_row(
            f"#{instance_id}",
            f"[{status_style}]{stats.status}[/{status_style}]",
            url_display,
            str(stats.cycles_completed),
            str(stats.total_clicks),
            str(stats.total_errors),
            uptime_str,
            activity
        )
    
    # Add totals row
    total_cycles_sum = sum(stats.cycles_completed for stats in instance_stats.values())
    total_clicks_sum = sum(stats.total_clicks for stats in instance_stats.values())
    total_errors_sum = sum(stats.total_errors for stats in instance_stats.values())
    
    table.add_row(
        "Total",
        "",
        "",
        str(total_cycles_sum),
        str(total_clicks_sum),
        str(total_errors_sum),
        "",
        ""
    )
    
    return table


async def display_status(stop_event):
    """Display live updating status table"""
    console = Console()
    
    with Live(generate_status_table(), console=console, refresh_per_second=2) as live:
        while not stop_event.is_set():
            await asyncio.sleep(0.5)
            live.update(generate_status_table())


async def main():
    """Main entry point"""
    console = Console()
    
    # Ask for number of instances
    console.print("\n[bold cyan]Multi-Instance Browser Automation[/bold cyan]")
    console.print("[yellow]How many instances do you want to run?[/yellow]")
    
    try:
        num_instances = int(input("Enter number (1-200): "))
        if num_instances < 1 or num_instances > 200:
            console.print("[red]Please enter a number between 1 and 200[/red]")
            return
    except ValueError:
        console.print("[red]Invalid input. Please enter a number.[/red]")
        return
    
    console.print(f"\n[green]Starting {num_instances} instance(s)...[/green]\n")
    
    stop_event = asyncio.Event()
    
    async with async_playwright() as playwright:
        # Create tasks for all instances
        instance_tasks = [
            run_instance_loop(i + 1, playwright)
            for i in range(num_instances)
        ]
        
        # Create display task
        display_task = display_status(stop_event)
        
        # Run all tasks
        try:
            await asyncio.gather(display_task, *instance_tasks)
        except KeyboardInterrupt:
            console.print("\n[yellow]Shutting down...[/yellow]")
            stop_event.set()


if __name__ == '__main__':
    asyncio.run(main())