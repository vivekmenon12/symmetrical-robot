import requests
from requests.auth import HTTPBasicAuth
import os
from bs4 import BeautifulSoup
import time
import json
import re

# WordPress credentials
username = "amanbbhagat"
password = "6gDVguBrfSaS9XEgYkguwZvu"
domain = "x-c60f79.ingress-haven.ewp.live"

# API endpoint
api_url = f"https://{domain}/wp-json/wp/v2/posts"

# Authentication
auth = HTTPBasicAuth(username, password)

# Folder path
folder_path = "/workspaces/codespaces-blank/scraped_movies"

# Number of files to process (set to 5 for testing)
max_files = 5

def extract_movie_data(html_content):
    """Extract movie data from HTML file"""
    soup = BeautifulSoup(html_content, 'html.parser')
    
    # Extract title
    title_elem = soup.find('h1', class_='title')
    title = title_elem.get_text().strip() if title_elem else "Movie Title"
    
    # Extract source URL
    source_url = ""
    source_link = soup.find('a', href=True)
    if source_link:
        source_url = source_link['href']
    
    # Extract main content
    content_div = soup.find('div', class_='thecontent')
    
    if not content_div:
        return None
    
    # Extract movie info
    movie_info = {}
    info_list = content_div.find_all('li')
    for item in info_list:
        text = item.get_text()
        if ':' in text:
            key, value = text.split(':', 1)
            movie_info[key.strip()] = value.strip()
    
    # Extract storyline
    storyline = ""
    storyline_div = content_div.find('div', class_='Z0LcW')
    if storyline_div:
        storyline = storyline_div.get_text().strip()
    
    # Extract screenshots
    screenshots = []
    images = content_div.find_all('img', class_='aligncenter')
    for img in images:
        if img.get('src'):
            screenshots.append(img['src'])
    
    # Extract download links
    download_links = []
    download_buttons = content_div.find_all('a', class_='maxbutton-download-links')
    for btn in download_buttons:
        parent_h4 = btn.find_parent('p').find_previous_sibling('h4')
        if parent_h4:
            link_text = parent_h4.get_text().strip()
            link_url = btn.get('href', '#')
            
            # Extract quality and additional info from link text
            quality = "Unknown"
            season_info = ""
            size_info = ""
            
            # Check for season information
            if 'Season' in link_text or 'season' in link_text or 'S0' in link_text:
                season_match = re.search(r'Season\s*(\d+)', link_text, re.IGNORECASE)
                if season_match:
                    season_info = f"Season {season_match.group(1)}"
                # Check for part information
                if 'Part' in link_text or 'part' in link_text:
                    part_match = re.search(r'Part(\d+)', link_text, re.IGNORECASE)
                    if part_match:
                        season_info += f" Part{part_match.group(1)}"
                # Check for volume information
                if 'Vol' in link_text or 'vol' in link_text:
                    vol_match = re.search(r'Vol(\d+)', link_text, re.IGNORECASE)
                    if vol_match:
                        season_info += f" Vol{vol_match.group(1)}"
            
            # Extract quality
            if '480p' in link_text or '480P' in link_text:
                quality = "480p"
            elif '720p' in link_text or '720P' in link_text:
                quality = "720p"
            elif '1080p' in link_text or '1080P' in link_text:
                quality = "1080p"
            elif '2160p' in link_text or '4K' in link_text or '4k' in link_text:
                quality = "2160p"
            
            # Check for encoding type
            encoding = ""
            if 'x264' in link_text or 'x.264' in link_text:
                encoding = "x264"
            elif 'x265' in link_text or 'x.265' in link_text or 'HEVC' in link_text:
                encoding = "x265"
            elif 'H264' in link_text or 'H.264' in link_text:
                encoding = "H264"
            
            # Check for bit rate
            bitrate = ""
            if '10Bit' in link_text or '10bit' in link_text or '10-bit' in link_text:
                bitrate = "10Bit"
            
            # Check for source quality
            source = ""
            if 'BluRay' in link_text or 'Bluray' in link_text:
                source = "BluRay"
            elif 'WEB-DL' in link_text or 'WEBDL' in link_text or 'WEBRip' in link_text:
                source = "WEB-DL"
            
            # Extract size
            size_match = re.search(r'\[([^\]]+(?:MB|GB))\]', link_text)
            if size_match:
                size_info = size_match.group(1)
            
            download_links.append({
                'text': link_text,
                'url': link_url,
                'quality': quality,
                'season_info': season_info,
                'encoding': encoding,
                'bitrate': bitrate,
                'source': source,
                'size': size_info
            })
    
    return {
        'title': title,
        'source_url': source_url,
        'movie_info': movie_info,
        'storyline': storyline,
        'screenshots': screenshots,
        'download_links': download_links
    }

def create_wordpress_content(movie_data):
    """Convert movie data to WordPress Gutenberg block format"""
    
    # Extract movie name and year from title
    movie_name = movie_data['movie_info'].get('Full Name', 'Movie')
    year_match = re.search(r'\((\d{4})\)', movie_data['title'])
    year = year_match.group(1) if year_match else '2024'
    
    # Get language and genres
    language = movie_data['movie_info'].get('Language', 'Hindi')
    genres_text = ""
    
    # Detect genres from title or info
    title_lower = movie_data['title'].lower()
    if 'horror' in title_lower:
        genres_text = "Horror, Mystery"
    elif 'action' in title_lower:
        genres_text = "Action"
    elif 'comedy' in title_lower:
        genres_text = "Comedy"
    elif 'drama' in title_lower:
        genres_text = "Drama"
    elif 'romance' in title_lower:
        genres_text = "Romance"
    elif 'thriller' in title_lower:
        genres_text = "Thriller"
    elif 'animation' in title_lower:
        genres_text = "Animation"
    else:
        genres_text = "Drama"
    
    # Get qualities
    qualities = []
    sizes = []
    for link in movie_data['download_links']:
        if '480p' in link['text'] or '480P' in link['text']:
            qualities.append('480p')
            # Extract size if available
            size_match = re.search(r'\[([^\]]+)\]', link['text'])
            if size_match:
                sizes.append(size_match.group(1))
        elif '720p' in link['text'] or '720P' in link['text']:
            qualities.append('720p')
            size_match = re.search(r'\[([^\]]+)\]', link['text'])
            if size_match:
                sizes.append(size_match.group(1))
        elif '1080p' in link['text'] or '1080P' in link['text']:
            qualities.append('1080p')
            size_match = re.search(r'\[([^\]]+)\]', link['text'])
            if size_match:
                sizes.append(size_match.group(1))
    
    if not qualities:
        qualities = ['480p', '720p']
        sizes = ['400MB', '1GB']
    
    quality_list = ' & '.join(qualities)
    size_text = ' & '.join(sizes) if sizes else '400MB & 1GB'
    
    # Start building content
    content = f"""<!-- wp:paragraph -->
<p>✅ Download <strong>{movie_name} ({year})</strong> Movie Dual Audio (Hindi-English) <strong>720p & 480p</strong> & 1080p. This is a Hindi movie and available in <strong>720p & 480p</strong> qualities. This is one of the best movie based on <strong>{genres_text}</strong>. This part of this series is <strong>now dubbed in <span style="color:#ff0000;">Hindi</span></strong>. Click on the Download links below to proceed</p>
<!-- /wp:paragraph -->

<!-- wp:paragraph -->
<p><strong>MoviesMod.com</strong> <em>is The Best Website/Platform For Bollywood And Hollywood HD Movies. We Provide Direct Google Drive Download Links For Fast And Secure Downloading. Just Click On Download Button And Follow Steps To Download And Watch Movies Online For Free.</em></p>
<!-- /wp:paragraph -->

<!-- wp:heading {{"textAlign":"center","level":3}} -->
<h3 class="wp-block-heading has-text-align-center"><span style="color:#008000;">Download {movie_name} ({year}) Hindi Dubbed 720p & 480p~ MoviesMod.Net</span></h3>
<!-- /wp:heading -->

<!-- wp:heading {{"level":3}} -->
<h3 class="wp-block-heading"><span style="color:#008080;">Movie Info:</span></h3>
<!-- /wp:heading -->

<!-- wp:list -->
<ul class="wp-block-list">"""
    
    # Add movie information
    info_items = [
        ('Full Name', movie_data['movie_info'].get('Full Name', movie_name)),
        ('Language', 'Dual Audio (Hindi-English)'),
        ('Release Year', year),
        ('Size', size_text),
        ('Quality', f'{quality_list} – BluRay'),
        ('Format', 'Mkv')
    ]
    
    for key, value in info_items:
        content += f"""<!-- wp:list-item -->
<li><strong>{key}:</strong> {value}</li>
<!-- /wp:list-item -->

"""
    
    content += """</ul>
<!-- /wp:list -->

<!-- wp:heading -->
<h2 class="wp-block-heading"><span style="color:#008080;">Storyline:</span></h2>
<!-- /wp:heading -->

<!-- wp:paragraph -->
<p>{storyline}</p>
<!-- /wp:paragraph -->

<!-- wp:heading -->
<h2 class="wp-block-heading"><span style="color:#008080;">ScreenShots:</span></h2>
<!-- /wp:heading -->

""".format(storyline=movie_data['storyline'] if movie_data['storyline'] else "A thrilling movie that takes you on an unforgettable journey. Watch as the story unfolds with amazing performances and stunning visuals.")
    
    # Add screenshots
    for screenshot in movie_data['screenshots'][:3]:  # Limit to 3 screenshots
        content += f"""<!-- wp:image {{"align":"center"}} -->
<figure class="wp-block-image aligncenter"><img src="{screenshot}" alt=""/></figure>
<!-- /wp:image -->

"""
    
    # Add download section headers and buttons
    download_sections = []
    is_series = False  # Flag to detect if it's a series
    
    for link in movie_data['download_links']:
        # Check if this is a series (has season/part/volume info)
        if link.get('season_info'):
            is_series = True
        
        download_sections.append({
            'quality': link['quality'],
            'season_info': link.get('season_info', ''),
            'encoding': link.get('encoding', ''),
            'bitrate': link.get('bitrate', ''),
            'source': link.get('source', ''),
            'size': link.get('size', ''),
            'url': link['url'],
            'text': link['text']
        })
    
    if download_sections:
        for section in download_sections:
            # Build quality description
            quality_desc = section['quality']
            if section.get('bitrate'):
                quality_desc += f" {section['bitrate']}"
            if section.get('encoding'):
                quality_desc += f" {section['encoding']}"
            if section.get('source'):
                quality_desc += f" {section['source']}"
            
            # Add Esubs if mentioned
            if 'Esub' in section.get('text', ''):
                quality_desc += " Esubs"
            
            # Build heading text based on whether it's a series or movie
            if is_series and section.get('season_info'):
                # For web series with season info
                heading_text = f"{section['season_info']} (Hindi-English) {quality_desc}"
                button_text = "Episode Links"
            else:
                # For movies or series without season info
                heading_text = f"Download {movie_name} (Hindi-English) {quality_desc}"
                button_text = "Download Links"
            
            # Add size if available
            if section.get('size'):
                heading_text += f" [{section['size']}]"
            
            content += f"""<!-- wp:heading {{"textAlign":"center","level":4}} -->
<h4 class="wp-block-heading has-text-align-center"><span style="color:#008080;">{heading_text}</span></h4>
<!-- /wp:heading -->

<!-- wp:paragraph {{"align":"center"}} -->
<p class="has-text-align-center"><a class="wp-block-button__link has-text-color has-background" href="{section['url']}" style="border-radius:5px;background-color:#1abc9c;color:#ffffff;padding:12px 30px;text-decoration:none;display:inline-block;font-weight:bold;" target="_blank" rel="nofollow noopener">{button_text}</a></p>
<!-- /wp:paragraph -->

"""
    else:
        # Default download sections if none found
        content += f"""<!-- wp:heading {{"textAlign":"center","level":4}} -->
<h4 class="wp-block-heading has-text-align-center"><span style="color:#008080;">Download {movie_name} (Hindi-English) 480p [300MB]</span></h4>
<!-- /wp:heading -->

<!-- wp:paragraph {{"align":"center"}} -->
<p class="has-text-align-center"><a class="wp-block-button__link has-text-color has-background" href="#" style="border-radius:5px;background-color:#1abc9c;color:#ffffff;padding:12px 30px;text-decoration:none;display:inline-block;font-weight:bold;" target="_blank" rel="nofollow noopener">Episode Links</a></p>
<!-- /wp:paragraph -->

<!-- wp:heading {{"textAlign":"center","level":4}} -->
<h4 class="wp-block-heading has-text-align-center"><span style="color:#008080;">Download {movie_name} (Hindi-English) 720p [1GB]</span></h4>
<!-- /wp:heading -->

<!-- wp:paragraph {{"align":"center"}} -->
<p class="has-text-align-center"><a class="wp-block-button__link has-text-color has-background" href="#" style="border-radius:5px;background-color:#1abc9c;color:#ffffff;padding:12px 30px;text-decoration:none;display:inline-block;font-weight:bold;" target="_blank" rel="nofollow noopener">Episode Links</a></p>
<!-- /wp:paragraph -->

"""
    
    # Add note about Hindi dubbing
    content += """<!-- wp:paragraph {{"align":"center"}} -->
<p class="has-text-align-center"><span style="color:#ff0000;"><strong>Note: This movie is now dubbed in Hindi.</strong></span></p>
<!-- /wp:paragraph -->

<!-- wp:spacer {{"height":"30px"}} -->
<div style="height:30px" aria-hidden="true" class="wp-block-spacer"></div>
<!-- /wp:spacer -->

"""
    
    # Add instructions section with matching colors
    content += f"""<!-- wp:paragraph {{"align":"center","style":{{"color":{{"background":"#ff6b6b","text":"#ffffff"}},"spacing":{{"padding":{{"top":"15px","right":"20px","bottom":"15px","left":"20px"}}}},"border":{{"radius":"8px"}}}}}} -->
<p class="has-text-align-center has-text-color has-background" style="border-radius:8px;color:#ffffff;background-color:#ff6b6b;padding-top:15px;padding-right:20px;padding-bottom:15px;padding-left:20px"><strong>Please Do Not Use VPN for Downloading Movies From Our Site.</strong></p>
<!-- /wp:paragraph -->

<!-- wp:paragraph {{"align":"center","style":{{"color":{{"background":"#51cf66","text":"#ffffff"}},"spacing":{{"padding":{{"top":"15px","right":"20px","bottom":"15px","left":"20px"}}}},"border":{{"radius":"8px"}}}}}} -->
<p class="has-text-align-center has-text-color has-background" style="border-radius:8px;color:#ffffff;background-color:#51cf66;padding-top:15px;padding-right:20px;padding-bottom:15px;padding-left:20px"><strong>Click On The Above <span style="color:#000000;">Download Button</span> Download File.</strong></p>
<!-- /wp:paragraph -->

<!-- wp:paragraph {{"align":"center","style":{{"color":{{"background":"#ffa94d","text":"#ffffff"}},"spacing":{{"padding":{{"top":"15px","right":"20px","bottom":"15px","left":"20px"}}}},"border":{{"radius":"8px"}}}}}} -->
<p class="has-text-align-center has-text-color has-background" style="border-radius:8px;color:#ffffff;background-color:#ffa94d;padding-top:15px;padding-right:20px;padding-bottom:15px;padding-left:20px"><strong>If You Find Any Broken Link Then <span style="color:#000000;">Report</span> To Us.</strong></p>
<!-- /wp:paragraph -->

<!-- wp:paragraph {{"align":"center","style":{{"color":{{"background":"#339af0","text":"#ffffff"}},"spacing":{{"padding":{{"top":"15px","right":"20px","bottom":"15px","left":"20px"}}}},"border":{{"radius":"8px"}}}}}} -->
<p class="has-text-align-center has-text-color has-background" style="border-radius:8px;color:#ffffff;background-color:#339af0;padding-top:15px;padding-right:20px;padding-bottom:15px;padding-left:20px"><strong><span style="color:#000000;">Comment</span> Your Queries And Requests Below in The Comment Box.</strong></p>
<!-- /wp:paragraph -->

<!-- wp:spacer {{"height":"50px"}} -->
<div style="height:50px" aria-hidden="true" class="wp-block-spacer"></div>
<!-- /wp:spacer -->"""
    
    return content

def create_slug_from_title(title):
    """Create URL-friendly slug from title"""
    # Remove special characters and convert to lowercase
    slug = title.lower()
    slug = slug.replace('(', '').replace(')', '').replace('[', '').replace(']', '')
    slug = slug.replace('|', '-').replace('||', '-')
    slug = slug.replace('{', '').replace('}', '')
    # Replace spaces and multiple dashes with single dash
    slug = '-'.join(slug.split())
    slug = '-'.join(filter(None, slug.split('-')))
    # Limit length
    slug = slug[:100]
    return slug

def upload_to_wordpress(movie_data, file_number):
    """Upload movie post to WordPress"""
    
    # Create content
    content = create_wordpress_content(movie_data)
    
    # Create slug
    slug = create_slug_from_title(movie_data['title'])
    
    # Extract movie name for better title
    movie_name = movie_data['movie_info'].get('Full Name', movie_data['title'])
    year_match = re.search(r'\((\d{4})\)', movie_data['title'])
    year = year_match.group(1) if year_match else ''
    language = movie_data['movie_info'].get('Language', 'Multi Audio')
    
    # Create better title
    if year:
        post_title = f"Download {movie_name} ({year}) {language}"
    else:
        post_title = movie_data['title']
    
    # Extract excerpt (first 160 characters of storyline)
    excerpt = movie_data['storyline'][:160] + "..." if movie_data['storyline'] else f"Download {movie_name} in HD quality with multiple download options."
    
    # Prepare post data
    post_data = {
        'title': post_title,
        'content': content,
        'status': 'draft',
        'slug': slug,
        'excerpt': excerpt,
        'format': 'standard'
    }
    
    try:
        response = requests.post(api_url, json=post_data, auth=auth)
        
        if response.status_code == 201:
            post_info = response.json()
            return {
                'success': True,
                'post_id': post_info['id'],
                'title': post_info['title']['rendered'],
                'link': post_info['link'],
                'file_number': file_number
            }
        else:
            return {
                'success': False,
                'error': f"HTTP {response.status_code}: {response.text[:200]}",
                'file_number': file_number
            }
            
    except Exception as e:
        return {
            'success': False,
            'error': str(e),
            'file_number': file_number
        }

def main():
    """Main function to process HTML files and upload to WordPress"""
    
    print("="*70)
    print("BULK HTML TO WORDPRESS CONVERTER - GUTENBERG BLOCK FORMAT")
    print("="*70)
    print(f"\nConfiguration:")
    print(f"  Domain: {domain}")
    print(f"  Folder: {folder_path}")
    print(f"  Max files to process: {max_files}")
    print(f"  Status: Draft")
    print(f"  Format: WordPress Gutenberg Blocks")
    print("="*70)
    
    # Check if folder exists
    if not os.path.exists(folder_path):
        print(f"\n❌ ERROR: Folder not found: {folder_path}")
        return
    
    # Get list of HTML files
    html_files = []
    for i in range(1, max_files + 1):
        file_path = os.path.join(folder_path, f"{i}.html")
        if os.path.exists(file_path):
            html_files.append((i, file_path))
    
    if not html_files:
        print(f"\n❌ No HTML files found in {folder_path}")
        return
    
    print(f"\n✅ Found {len(html_files)} HTML files to process\n")
    
    # Process each file
    results = []
    
    for file_number, file_path in html_files:
        print(f"\n{'='*70}")
        print(f"Processing file {file_number}: {os.path.basename(file_path)}")
        print(f"{'='*70}")
        
        try:
            # Read HTML file
            with open(file_path, 'r', encoding='utf-8') as f:
                html_content = f.read()
            
            # Extract movie data
            print("  📄 Extracting movie data...")
            movie_data = extract_movie_data(html_content)
            
            if not movie_data:
                print(f"  ❌ Could not extract data from file {file_number}")
                results.append({
                    'success': False,
                    'error': 'Could not extract data',
                    'file_number': file_number
                })
                continue
            
            print(f"  ✓ Title: {movie_data['title'][:60]}...")
            print(f"  ✓ Movie info fields: {len(movie_data['movie_info'])}")
            print(f"  ✓ Screenshots: {len(movie_data['screenshots'])}")
            print(f"  ✓ Download links: {len(movie_data['download_links'])}")
            
            # Upload to WordPress
            print("  📤 Uploading to WordPress in Gutenberg format...")
            result = upload_to_wordpress(movie_data, file_number)
            results.append(result)
            
            if result['success']:
                print(f"  ✅ SUCCESS!")
                print(f"     Post ID: {result['post_id']}")
                print(f"     Preview: {result['link']}")
            else:
                print(f"  ❌ FAILED: {result['error']}")
            
            # Add delay to avoid rate limiting
            if file_number < len(html_files):
                time.sleep(2)  # 2 second delay between uploads
                
        except Exception as e:
            print(f"  ❌ ERROR processing file: {str(e)}")
            results.append({
                'success': False,
                'error': str(e),
                'file_number': file_number
            })
    
    # Print summary
    print(f"\n{'='*70}")
    print("SUMMARY")
    print(f"{'='*70}")
    
    successful = [r for r in results if r['success']]
    failed = [r for r in results if not r['success']]
    
    print(f"\n✅ Successful uploads: {len(successful)}/{len(results)}")
    print(f"❌ Failed uploads: {len(failed)}/{len(results)}")
    
    if successful:
        print(f"\n📝 Successfully uploaded posts:")
        for result in successful:
            print(f"   File {result['file_number']}: {result['title'][:50]}...")
            print(f"   Link: {result['link']}")
    
    if failed:
        print(f"\n❌ Failed uploads:")
        for result in failed:
            print(f"   File {result['file_number']}: {result['error'][:80]}")
    
    print(f"\n{'='*70}")
    print(f"All posts are saved as DRAFTS in WordPress Gutenberg format!")
    print(f"Review them in WordPress admin before publishing.")
    print(f"{'='*70}")

if __name__ == "__main__":
    main()