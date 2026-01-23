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

AUTH = 'brd-customer-hl_7e13f8c0-zone-scraping_browser1-country-us:lj6in874iy6d'
SBR_WS_CDP = f'wss://{AUTH}@brd.superproxy.io:9222'

@dataclass
class MouseState:
    """Track persistent mouse position throughout session"""
    x: float = 0.0
    y: float = 0.0
    
@dataclass
class PersonalityProfile:
    """Behavioral parameters for consistent human-like variation"""
    reading_speed: float  # 0.5-2.0x multiplier for pause durations
    click_eagerness: float  # 0.3-0.9 probability of clicking vs scrolling
    scroll_pace: float  # 0.5-2.0x multiplier for scroll speeds
    precision: float  # 0.7-0.95 for click accuracy
    patience: float  # 0.5-2.0x multiplier for waiting times
    
    @staticmethod
    def generate_random():
        """Generate random but realistic personality"""
        return PersonalityProfile(
            reading_speed=random.uniform(0.6, 1.8),
            click_eagerness=random.uniform(0.4, 0.85),
            scroll_pace=random.uniform(0.7, 1.6),
            precision=random.uniform(0.75, 0.92),
            patience=random.uniform(0.7, 1.8)
        )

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
    mouse_state: Optional[MouseState] = None
    personality: Optional[PersonalityProfile] = None
    scroll_depth: float = 0.0
    hovers: int = 0
    
    def __post_init__(self):
        if self.start_time is None:
            self.start_time = datetime.now()
        if self.mouse_state is None:
            self.mouse_state = MouseState()
        if self.personality is None:
            self.personality = PersonalityProfile.generate_random()

# Global stats storage
instance_stats = {}
total_cycles = 0


async def humanized_mouse_movement(page, mouse_state, end_x, end_y, steps=None, speed_multiplier=1.0):
    """
    Move mouse in a curved, human-like path from current position to end position
    Updates mouse_state with final position
    """
    start_x = mouse_state.x
    start_y = mouse_state.y
    
    if steps is None:
        # Calculate steps based on distance
        distance = ((end_x - start_x)**2 + (end_y - start_y)**2)**0.5
        steps = int(random.randint(20, 35) * (distance / 500))
        steps = max(10, min(steps, 60))
    
    # Add some randomness to the curve
    curve_intensity = random.uniform(0.15, 0.4)
    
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
        
        final_x = x + jitter_x
        final_y = y + jitter_y
        
        await page.mouse.move(final_x, final_y)
        
        # Update mouse state
        mouse_state.x = final_x
        mouse_state.y = final_y
        
        # Variable delay between movements with speed multiplier
        await asyncio.sleep(random.uniform(0.003, 0.015) / speed_multiplier)


async def scanning_movements(page, mouse_state, duration_seconds, viewport_width, viewport_height, personality):
    """
    Perform realistic scanning/reading mouse movements
    """
    start_time = asyncio.get_event_loop().time()
    
    while (asyncio.get_event_loop().time() - start_time) < duration_seconds:
        # Scanning pattern: move across sections of the page
        scan_type = random.choice(['horizontal_scan', 'vertical_scan', 'focus_area', 'idle'])
        
        if scan_type == 'horizontal_scan':
            # Simulate reading lines
            y = random.randint(int(viewport_height * 0.2), int(viewport_height * 0.7))
            for _ in range(random.randint(2, 4)):
                left_x = random.randint(50, int(viewport_width * 0.2))
                right_x = random.randint(int(viewport_width * 0.6), viewport_width - 50)
                await humanized_mouse_movement(page, mouse_state, right_x, y, speed_multiplier=1.5)
                await asyncio.sleep(random.uniform(0.4, 1.2) * personality.reading_speed)
                y += random.randint(40, 80)
                
        elif scan_type == 'vertical_scan':
            # Scan down the page
            x = random.randint(int(viewport_width * 0.3), int(viewport_width * 0.7))
            for _ in range(random.randint(2, 3)):
                y = random.randint(100, viewport_height - 100)
                await humanized_mouse_movement(page, mouse_state, x, y, speed_multiplier=2.0)
                await asyncio.sleep(random.uniform(0.2, 0.6))
                
        elif scan_type == 'focus_area':
            # Focus on specific area with micro-movements
            center_x = random.randint(int(viewport_width * 0.3), int(viewport_width * 0.7))
            center_y = random.randint(int(viewport_height * 0.2), int(viewport_height * 0.6))
            for _ in range(random.randint(3, 6)):
                offset_x = random.randint(-60, 60)
                offset_y = random.randint(-40, 40)
                await humanized_mouse_movement(page, mouse_state, center_x + offset_x, center_y + offset_y)
                await asyncio.sleep(random.uniform(0.3, 0.8) * personality.reading_speed)
        else:
            # Idle - small movements or no movement
            if random.random() < 0.5:
                offset_x = random.randint(-10, 10)
                offset_y = random.randint(-10, 10)
                await humanized_mouse_movement(page, mouse_state, mouse_state.x + offset_x, mouse_state.y + offset_y)
            await asyncio.sleep(random.uniform(0.8, 2.5) * personality.patience)


async def smooth_scroll(page, mouse_state, amount, viewport_height, personality):
    """
    Smooth scroll with momentum and easing
    """
    # Scroll in steps for smooth effect
    steps = random.randint(8, 15)
    step_amount = amount / steps
    
    for i in range(steps):
        # Ease out effect - deceleration
        t = i / steps
        ease_factor = 1 - (1 - t) ** 2
        current_step = step_amount * (0.3 + 0.7 * ease_factor)
        
        await page.mouse.wheel(0, current_step)
        await asyncio.sleep(random.uniform(0.01, 0.03) / personality.scroll_pace)
    
    # Small random mouse movement during scroll (natural behavior)
    if random.random() < 0.6:
        offset_x = random.randint(-30, 30)
        offset_y = random.randint(-20, 20)
        new_x = max(50, min(mouse_state.x + offset_x, 1200))
        new_y = max(50, min(mouse_state.y + offset_y, viewport_height - 50))
        await humanized_mouse_movement(page, mouse_state, new_x, new_y, speed_multiplier=2.0)

async def reading_pause(page, mouse_state, viewport_width, viewport_height, personality):
    """
    Realistic reading pause with micro-movements
    """
    # Base reading time
    base_duration = random.uniform(2.5, 7.0) * personality.reading_speed
    
    # Occasional longer "engaged reading"
    if random.random() < 0.2:
        base_duration *= random.uniform(1.5, 2.5)
    
    start_time = asyncio.get_event_loop().time()
    
    while (asyncio.get_event_loop().time() - start_time) < base_duration:
        # Micro-movements during reading
        if random.random() < 0.4:
            offset_x = random.randint(-40, 40)
            offset_y = random.randint(-30, 30)
            new_x = max(50, min(mouse_state.x + offset_x, viewport_width - 50))
            new_y = max(50, min(mouse_state.y + offset_y, viewport_height - 50))
            await humanized_mouse_movement(page, mouse_state, new_x, new_y, speed_multiplier=0.5)
        
        await asyncio.sleep(random.uniform(0.5, 1.5))

async def calculate_element_attention_score(element, box, viewport_height, scroll_y, mouse_x, mouse_y):
    """
    Calculate attention weight for element selection (higher = more likely to click)
    """
    score = 100.0
    
    # Position weight - above fold is much more likely to be noticed
    if box['y'] < viewport_height * 0.5:
        score *= 3.0
    elif box['y'] < viewport_height:
        score *= 1.5
    else:
        score *= 0.3
    
    # Size weight - larger elements attract more attention
    element_area = box['width'] * box['height']
    if element_area > 10000:
        score *= 2.0
    elif element_area > 5000:
        score *= 1.5
    elif element_area < 500:
        score *= 0.3
    
    # Center bias - elements near center are more noticed
    center_x = box['x'] + box['width'] / 2
    distance_from_center = abs(center_x - 640) / 640
    score *= (1.5 - distance_from_center)
    
    # Distance from mouse (proximity bias)
    mouse_distance = ((box['x'] - mouse_x)**2 + (box['y'] - mouse_y)**2)**0.5
    if mouse_distance < 200:
        score *= 2.0
    elif mouse_distance > 800:
        score *= 0.5
    
    # Tag-based semantic importance
    try:
        tag_name = await element.evaluate('el => el.tagName.toLowerCase()')
        if tag_name == 'button':
            score *= 2.5
        elif tag_name == 'a':
            # Check if it looks like a CTA
            text = await element.text_content() or ''
            text_lower = text.lower()
            if any(keyword in text_lower for keyword in ['click', 'view', 'read', 'more', 'learn', 'get', 'start', 'buy', 'sign']):
                score *= 2.0
            else:
                score *= 1.2
    except:
        pass
    
    return score

async def try_click_random_element(page, viewport_width, viewport_height, instance_id):
    """
    Find and click element with guaranteed discovery and human-like behavior
    Returns True if clicked, False if abandoned
    """
    stats = instance_stats[instance_id]
    mouse_state = stats.mouse_state
    personality = stats.personality
    
    try:
        # GUARANTEED ELEMENT DISCOVERY
        # Wait for page to be fully interactive
        await page.wait_for_load_state('networkidle', timeout=10000)
        
        # Progressive waiting strategy
        max_attempts = 4
        clickable_elements = []
        
        for attempt in range(max_attempts):
            # Wait for interactive elements
            try:
                await page.wait_for_selector('a, button, [role="button"]', timeout=5000, state='visible')
            except:
                if attempt < max_attempts - 1:
                    stats.last_activity = f"Waiting for elements (attempt {attempt + 1})"
                    await asyncio.sleep(random.uniform(1.5, 3.0) * personality.patience)
                    continue
            
            # Get all clickable elements
            clickable_elements = await page.query_selector_all('a, button, [role="button"], [onclick], input[type="submit"]')
            
            if clickable_elements:
                break
            
            if attempt < max_attempts - 1:
                stats.last_activity = "Retrying element discovery"
                await asyncio.sleep(random.uniform(2.0, 4.0) * personality.patience)
        
        if not clickable_elements:
            stats.last_activity = "No clickable elements found"
            return False
        
        # Filter and score visible elements
        scored_elements = []
        scroll_y = await page.evaluate('window.scrollY')
        
        for element in clickable_elements:
            try:
                box = await element.bounding_box()
                is_visible = await element.is_visible()
                
                # Filter criteria: visible, reasonable size, on or near viewport
                if box and is_visible and box['width'] > 10 and box['height'] > 10:
                    # Exclude elements that are likely tracking pixels or hidden
                    if box['width'] < 5 or box['height'] < 5:
                        continue
                    
                    # Calculate attention score
                    score = await calculate_element_attention_score(
                        element, box, viewport_height, scroll_y, mouse_state.x, mouse_state.y
                    )
                    
                    scored_elements.append((element, box, score))
            except:
                continue
        
        if not scored_elements:
            stats.last_activity = "No suitable elements found"
            return False
        
        # WEIGHTED SELECTION - sort by score and select with weighted randomness
        scored_elements.sort(key=lambda x: x[2], reverse=True)
        
        # Top 30% get higher selection probability
        top_count = max(1, len(scored_elements) // 3)
        weights = [3.0] * top_count + [1.0] * (len(scored_elements) - top_count)
        
        element, box, score = random.choices(scored_elements, weights=weights, k=1)[0]
        
        # Scroll element into view smoothly if needed
        await element.scroll_into_view_if_needed()
        await asyncio.sleep(random.uniform(0.4, 0.9) * personality.patience)
        
        # Get updated bounding box after scroll
        box = await element.bounding_box()
        if not box:
            return False
        
        # APPROACH BEHAVIOR - move toward element gradually
        stats.last_activity = "Approaching element"
        
        # First move to general area (not directly to element)
        approach_x = box['x'] + box['width'] * random.uniform(-0.5, 1.5)
        approach_y = box['y'] + box['height'] * random.uniform(-0.3, 1.3)
        approach_x = max(50, min(approach_x, viewport_width - 50))
        approach_y = max(50, min(approach_y, viewport_height - 50))
        
        await humanized_mouse_movement(page, mouse_state, approach_x, approach_y, speed_multiplier=1.2)
        await asyncio.sleep(random.uniform(0.2, 0.5))
        
        # Calculate final click position (with precision variance)
        base_click_x = box['x'] + box['width'] * random.uniform(0.35, 0.65)
        base_click_y = box['y'] + box['height'] * random.uniform(0.35, 0.65)
        
        # Apply precision factor
        precision_offset_x = (random.random() - 0.5) * box['width'] * (1 - personality.precision)
        precision_offset_y = (random.random() - 0.5) * box['height'] * (1 - personality.precision)
        
        click_x = base_click_x + precision_offset_x
        click_y = base_click_y + precision_offset_y
        
        # Move to element
        await humanized_mouse_movement(page, mouse_state, click_x, click_y, speed_multiplier=0.8)
        
        # HOVER BEHAVIOR - critical for analytics
        stats.last_activity = "Hovering on element"
        stats.hovers += 1
        
        # Trigger hover event
        await page.mouse.move(click_x, click_y)
        
        # Hover duration with micro-movements
        hover_duration = random.uniform(0.8, 2.5) * personality.patience
        hover_start = asyncio.get_event_loop().time()
        
        while (asyncio.get_event_loop().time() - hover_start) < hover_duration:
            # Small wiggle on element
            if random.random() < 0.5:
                wiggle_x = click_x + random.uniform(-5, 5)
                wiggle_y = click_y + random.uniform(-5, 5)
                await page.mouse.move(wiggle_x, wiggle_y)
                mouse_state.x = wiggle_x
                mouse_state.y = wiggle_y
            
            await asyncio.sleep(random.uniform(0.15, 0.4))
        
        # Occasionally abandon click (changed mind)
        if random.random() < 0.08:  # 8% abandon rate
            stats.last_activity = "Abandoned click"
            # Move away
            away_x = click_x + random.randint(-150, 150)
            away_y = click_y + random.randint(-100, 100)
            await humanized_mouse_movement(page, mouse_state, away_x, away_y)
            return False
        
        # CLICK with possible misclick correction
        first_attempt_success = random.random() < (0.75 + personality.precision * 0.2)
        
        if not first_attempt_success:
            # Misclick - need correction
            stats.last_activity = "Correcting position"
            await asyncio.sleep(random.uniform(0.1, 0.3))
            # Correct position
            corrected_x = base_click_x + random.uniform(-3, 3)
            corrected_y = base_click_y + random.uniform(-3, 3)
            await humanized_mouse_movement(page, mouse_state, corrected_x, corrected_y, speed_multiplier=1.5)
            click_x = corrected_x
            click_y = corrected_y
        
        # Final pause before click
        await asyncio.sleep(random.uniform(0.08, 0.25))
        
        # EXECUTE CLICK
        stats.last_activity = "Clicking element"
        
        # Occasionally double-click on certain elements
        double_click = random.random() < 0.05
        
        if double_click:
            await page.mouse.click(click_x, click_y, click_count=2, delay=random.uniform(50, 150))
        else:
            await page.mouse.click(click_x, click_y, delay=random.uniform(30, 120))
        
        # Update stats
        stats.total_clicks += 1
        stats.last_activity = "Clicked element"
        
        return True
        
    except Exception as e:
        stats.last_activity = f"Click error: {str(e)[:30]}"
        return False


async def interact_with_page(page, min_duration, max_duration, instance_id, click_probability=0.4):
    """
    Organic page interaction with guaranteed engagement for analytics
    """
    stats = instance_stats[instance_id]
    mouse_state = stats.mouse_state
    personality = stats.personality
    
    viewport_size = page.viewport_size
    viewport_width = viewport_size['width']
    viewport_height = viewport_size['height']
    
    duration = random.randint(min_duration, max_duration)
    stats.last_activity = f"Interacting ({duration}s)"
    
    start_time = asyncio.get_event_loop().time()
    
    # Initialize mouse position if needed
    if mouse_state.x == 0 and mouse_state.y == 0:
        mouse_state.x = random.randint(int(viewport_width * 0.3), int(viewport_width * 0.7))
        mouse_state.y = random.randint(100, 300)
    
    # Track page metrics for analytics
    scroll_milestones = {25: False, 50: False, 75: False}
    total_page_height = await page.evaluate('document.documentElement.scrollHeight')
    clicks_performed = 0
    
    # INITIAL PAGE ASSESSMENT - critical warmup phase
    stats.last_activity = "Assessing page"
    await asyncio.sleep(random.uniform(1.2, 2.8) * personality.patience)
    
    # Initial scan
    await scanning_movements(page, mouse_state, random.uniform(2, 4), viewport_width, viewport_height, personality)
    
    elapsed = asyncio.get_event_loop().time() - start_time
    
    # MAIN INTERACTION LOOP
    while elapsed < duration:
        # Update scroll depth for analytics
        current_scroll = await page.evaluate('window.scrollY')
        stats.scroll_depth = min(100, (current_scroll / max(total_page_height - viewport_height, 1)) * 100)
        
        # Check scroll milestones
        for milestone, reached in scroll_milestones.items():
            if not reached and stats.scroll_depth >= milestone:
                scroll_milestones[milestone] = True
                stats.last_activity = f"Reached {milestone}% depth"
        
        # Decide action based on personality and time remaining
        time_remaining = duration - elapsed
        action_choice = random.random()
        
        # Prioritize clicks if we haven't clicked enough
        adjusted_click_prob = personality.click_eagerness
        if clicks_performed < 2 and time_remaining > 10:
            adjusted_click_prob = min(0.9, adjusted_click_prob * 1.8)
        
        if action_choice < adjusted_click_prob:
            # TRY TO CLICK
            stats.last_activity = "Looking for element"
            clicked = await try_click_random_element(page, viewport_width, viewport_height, instance_id)
            
            if clicked:
                clicks_performed += 1
                
                # Post-click behavior
                await asyncio.sleep(random.uniform(0.6, 1.8) * personality.patience)
                
                # Check for page changes
                try:
                    new_url = page.url
                    # If still on same page or modal opened, continue interacting
                    await asyncio.sleep(random.uniform(0.4, 1.0))
                    
                    # Brief post-click observation
                    await scanning_movements(page, mouse_state, random.uniform(2, 5), 
                                           viewport_width, viewport_height, personality)
                except:
                    pass
            else:
                # Click failed/abandoned - do reading instead
                stats.last_activity = "Reading content"
                await reading_pause(page, mouse_state, viewport_width, viewport_height, personality)
        
        elif action_choice < (adjusted_click_prob + 0.35):
            # SCROLL AND READ pattern
            stats.last_activity = "Scrolling page"
            
            # Mostly scroll down, occasionally up
            if random.random() < 0.85:
                # Scroll down
                scroll_amount = random.randint(200, 600) * personality.scroll_pace
            else:
                # Small scroll up (re-reading)
                scroll_amount = random.randint(-250, -80)
            
            await smooth_scroll(page, mouse_state, scroll_amount, viewport_height, personality)
            
            # Reading pause after scroll
            await reading_pause(page, mouse_state, viewport_width, viewport_height, personality)
            
        else:
            # ACTIVE READING with scanning
            stats.last_activity = "Reading section"
            scan_duration = random.uniform(3, 8) * personality.reading_speed
            await scanning_movements(page, mouse_state, scan_duration, viewport_width, viewport_height, personality)
        
        # Occasional idle moments (distraction)
        if random.random() < 0.08:
            stats.last_activity = "Idle"
            await asyncio.sleep(random.uniform(1.0, 3.5) * personality.patience)
        
        elapsed = asyncio.get_event_loop().time() - start_time
    
    # ENSURE MINIMUM ENGAGEMENT for analytics
    if clicks_performed == 0:
        stats.last_activity = "Ensuring engagement"
        # Force at least one click attempt
        await try_click_random_element(page, viewport_width, viewport_height, instance_id)
    
    if stats.scroll_depth < 30:
        # Ensure some scrolling happened
        stats.last_activity = "Final scroll"
        await smooth_scroll(page, mouse_state, random.randint(400, 800), viewport_height, personality)
        await asyncio.sleep(random.uniform(1.0, 2.5) * personality.reading_speed)
    
    stats.last_activity = "Interaction complete"


async def run_single_cycle(pw, instance_id):
    """Run a single browser cycle for an instance with guaranteed success"""
    browser = None
    page = None
    try:
        stats = instance_stats[instance_id]
        stats.status = "Connecting"
        stats.last_activity = "Connecting to browser"
        
        browser = await pw.chromium.connect_over_cdp(SBR_WS_CDP)
        
        page = await browser.new_page()
        
        # Selective resource blocking - allow analytics/tracking while blocking heavy media
        async def block_media(route, request):
            """Selectively block heavy resources while allowing critical tracking/analytics"""
            resource_type = request.resource_type
            url = request.url.lower()
            
            # ALWAYS ALLOW - Critical for tracking and analytics
            # Allow all scripts (analytics, tracking, monitoring scripts)
            if resource_type in ['script', 'xhr', 'fetch', 'websocket', 'manifest']:
                await route.continue_()
                return
            
            # Allow stylesheets (page functionality)
            if resource_type == 'stylesheet':
                await route.continue_()
                return
            
            # Allow documents and iframes (page structure)
            if resource_type in ['document', 'subdocument']:
                await route.continue_()
                return
            
            # IMAGES - Allow small images and tracking pixels, block large ones
            if resource_type == 'image':
                # Allow common tracking/analytics domains
                if any(domain in url for domain in [
                    'google-analytics.com', 'googletagmanager.com', 'facebook.com',
                    'doubleclick.net', 'analytics', 'tracking', 'pixel', 'beacon',
                    'stats', 'matomo', 'piwik', 'hotjar', 'clarity.ms', 'mouseflow',
                    'monitech', 'track', 'event', 'segment.com', 'amplitude.com'
                ]):
                    await route.continue_()
                    return
                
                # Allow small image files (likely icons or tracking pixels)
                if any(ext in url for ext in ['.svg', '.ico', 'icon', 'logo', 'pixel']):
                    await route.continue_()
                    return
                
                # Block large image formats to save bandwidth
                if any(ext in url for ext in ['.jpg', '.jpeg', '.png', '.gif', '.webp', '.bmp']):
                    # Allow if URL suggests it's small/important
                    if any(keyword in url for keyword in ['thumb', 'small', 'icon', '16x16', '32x32', '64x64']):
                        await route.continue_()
                        return
                    # Block large images
                    await route.abort()
                    return
            
            # FONTS - Allow (needed for proper rendering, usually cached)
            if resource_type == 'font':
                await route.continue_()
                return
            
            # MEDIA - Block heavy video/audio files
            if resource_type == 'media':
                await route.abort()
                return
            
            # Block video/audio file extensions
            video_audio_extensions = [
                '.mp4', '.webm', '.ogg', '.mp3', '.wav', '.flac', '.aac', '.m4a',
                '.avi', '.mov', '.wmv', '.flv', '.mkv', '.m4v', '.m3u8'
            ]
            
            if any(url.endswith(ext) for ext in video_audio_extensions):
                await route.abort()
                return
            
            # Allow everything else (important for tracking scripts, API calls, etc.)
            await route.continue_()
        
        # Enable request interception
        await page.route('**/*', block_media)
        
        # Select random URL
        selected_url = random.choice(URLS)
        stats.current_url = selected_url
        stats.status = "Loading"
        stats.last_activity = f"Loading {selected_url}"
        
        # Navigate to the page with retries
        max_retries = 3
        loaded = False
        
        for attempt in range(max_retries):
            try:
                await page.goto(selected_url, wait_until='domcontentloaded', timeout=60000)
                loaded = True
                break
            except Exception as nav_error:
                if attempt < max_retries - 1:
                    stats.last_activity = f"Retry loading ({attempt + 2}/{max_retries})"
                    await asyncio.sleep(random.uniform(2, 4))
                else:
                    raise nav_error
        
        if not loaded:
            raise Exception("Failed to load page after retries")
        
        stats.status = "Active"
        stats.last_activity = "Page loaded"
        
        # CRITICAL: Wait for page to be fully ready
        try:
            await page.wait_for_load_state('networkidle', timeout=15000)
        except:
            # Continue even if timeout - page might be functional
            pass
        
        # Dynamic content settling time
        await asyncio.sleep(random.uniform(2.0, 4.0) * stats.personality.patience)
        
        # Initialize mouse at realistic starting position
        if stats.mouse_state.x == 0:
            stats.mouse_state.x = random.randint(300, 900)
            stats.mouse_state.y = random.randint(150, 400)
        
        # GUARANTEED INTERACTION SESSION
        # Extended duration for monitech sites to ensure full engagement
        min_duration = random.randint(25, 35)  # Increased minimum
        max_duration = random.randint(45, 75)  # Longer sessions
        
        await interact_with_page(page, min_duration=min_duration, max_duration=max_duration, 
                                instance_id=instance_id, click_probability=0.8)
        
        # GRACEFUL EXIT - don't just close abruptly
        stats.last_activity = "Preparing to exit"
        
        # Final small action before leaving
        if random.random() < 0.5:
            scroll_amount = random.randint(-200, 200)
            await page.mouse.wheel(0, scroll_amount)
        
        await asyncio.sleep(random.uniform(0.8, 2.0))
        
        stats.cycles_completed += 1
        stats.last_activity = "Cycle complete"
        
    except Exception as e:
        stats.status = "Error"
        stats.total_errors += 1
        error_msg = str(e)[:50]  # Truncate long errors
        stats.last_error = error_msg
        stats.last_activity = f"Error: {error_msg}"
    
    finally:
        if page:
            try:
                await page.close()
            except:
                pass
        if browser:
            try:
                stats.last_activity = "Closing browser"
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
        title="🌐 Multi-Instance Browser Automation Status (Humanized)",
        box=box.ROUNDED,
        show_header=True,
        header_style="bold magenta",
        title_style="bold cyan",
        border_style="bright_blue",
    )
    
    table.add_column("ID", style="cyan", justify="center", width=4)
    table.add_column("Status", style="bold", justify="center", width=12)
    table.add_column("URL", style="blue", width=18)
    table.add_column("Cycles", style="green", justify="center", width=7)
    table.add_column("Clicks", style="yellow", justify="center", width=7)
    table.add_column("Hovers", style="bright_cyan", justify="center", width=7)
    table.add_column("Scroll%", style="bright_magenta", justify="center", width=7)
    table.add_column("Errors", style="red", justify="center", width=7)
    table.add_column("Uptime", style="magenta", justify="center", width=9)
    table.add_column("Last Activity", style="white", width=22)
    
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
        activity = stats.last_activity[:20] + "..." if len(stats.last_activity) > 20 else stats.last_activity
        
        # Format scroll depth
        scroll_display = f"{int(stats.scroll_depth)}%" if stats.scroll_depth > 0 else "-"
        
        table.add_row(
            f"#{instance_id}",
            f"[{status_style}]{stats.status}[/{status_style}]",
            url_display,
            str(stats.cycles_completed),
            str(stats.total_clicks),
            str(stats.hovers),
            scroll_display,
            str(stats.total_errors),
            uptime_str,
            activity
        )
    
    # Add totals row
    total_cycles_sum = sum(stats.cycles_completed for stats in instance_stats.values())
    total_clicks_sum = sum(stats.total_clicks for stats in instance_stats.values())
    total_hovers_sum = sum(stats.hovers for stats in instance_stats.values())
    total_errors_sum = sum(stats.total_errors for stats in instance_stats.values())
    avg_scroll = sum(stats.scroll_depth for stats in instance_stats.values()) / max(len(instance_stats), 1)
    
    table.add_row(
        "Total",
        "",
        "",
        str(total_cycles_sum),
        str(total_clicks_sum),
        str(total_hovers_sum),
        f"{int(avg_scroll)}%",
        str(total_errors_sum),
        "",
        f"{len(instance_stats)} instances"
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