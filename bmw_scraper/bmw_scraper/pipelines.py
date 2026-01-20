import os
import re
from itemadapter import ItemAdapter


class SaveArticlePipeline:
    """Pipeline to save articles as individual text files"""
    
    def __init__(self, output_dir='data'):
        self.output_dir = output_dir
        self.article_count = 0
    
    @classmethod
    def from_crawler(cls, crawler):
        return cls(
            output_dir=crawler.settings.get('OUTPUT_DIR', 'data')
        )
    
    def open_spider(self, spider):
        """Create output directory when spider starts"""
        os.makedirs(self.output_dir, exist_ok=True)
    
    def process_item(self, item, spider):
        """Process and save each article"""
        adapter = ItemAdapter(item)
        self.article_count += 1
        
        # Sanitize filename
        title = adapter.get('title', f'article_{self.article_count}')
        filename = re.sub(r'[^A-Za-z0-9]+', '_', title)[:100]
        filename = f"{self.article_count:04d}_{filename}.txt"
        filepath = os.path.join(self.output_dir, filename)
        
        # Format content
        lines = [
            "=" * 80,
            adapter.get('title', 'Untitled'),
            "=" * 80,
            "",
        ]
        
        # Add metadata
        if adapter.get('type'):
            lines.append(f"Type: {adapter.get('type')}")
        if adapter.get('date'):
            lines.append(f"Date: {adapter.get('date')}")
        if adapter.get('datetime'):
            lines.append(f"DateTime: {adapter.get('datetime')}")
        if adapter.get('categories'):
            lines.append(f"Categories: {', '.join(adapter.get('categories', []))}")
        if adapter.get('url'):
            lines.append(f"URL: {adapter.get('url')}")
        
        lines.extend([
            "",
            "-" * 80,
            "",
            "Summary:",
            "-" * 80,
            adapter.get('description', ''),
            "",
            "Full Content:",
            "-" * 80,
            adapter.get('full_content', ''),
        ])
        
        # Add photo URLs if available
        photo_urls = adapter.get('photo_urls', [])
        if photo_urls:
            lines.extend([
                "",
                "Photos:",
                "-" * 80
            ])
            for url in photo_urls:
                lines.append(url)
        
        # Write file
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write('\n'.join(lines))
        
        spider.logger.info(f"Saved article: {filename}")
        return item
