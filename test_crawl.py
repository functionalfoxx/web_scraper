import unittest
from crawl import (
    normalize_url, 
    get_heading_from_html, 
    get_first_paragraph_from_html, 
    get_urls_from_html,
    extract_page_data)

class TestCrawl(unittest.TestCase):
    def test_normalize_url(self):
        self.assertEqual(normalize_url("https://www.boot.dev/blog/path"), "www.boot.dev/blog/path")

    def test_http_vs_https(self):
        self.assertEqual(normalize_url("http://www.boot.dev/blog/path/"), "www.boot.dev/blog/path")

    def test_trailing_slash(self):
        self.assertEqual(normalize_url("https://www.boot.dev/blog/path/"), "www.boot.dev/blog/path")

    def test_mixed_case_domain(self):
        self.assertEqual(normalize_url("HTTPS://WWW.BOOT.DEV/BLOG/PATH"), "www.boot.dev/blog/path")

    def test_with_query_and_fragment(self):
        self.assertEqual(normalize_url("https://www.boot.dev/blog/path/?utm=123#section"), "www.boot.dev/blog/path")

    def test_only_domain(self):
        self.assertEqual(normalize_url("https://www.boot.dev/"), "www.boot.dev")

    def test_get_heading_from_html(self):
        html1 = "<html><body><h1>Title 1</h1></body></html>"
        html2 = "<html><body><h2>Subtitle</h2></body></html>"
        html3 = "<html><body><p>No heading</p></body></html>"

        self.assertEqual(get_heading_from_html(html1), "Title 1")
        self.assertEqual(get_heading_from_html(html2), "Subtitle")
        self.assertEqual(get_heading_from_html(html3), "")

    def test_get_first_paragraph_from_html(self):
        html1 = "<html><body><main><p>Paragraph 1</p></main></body></html>"
        html2 = "<html><body><p>Paragraph 2</p></body></html>"
        html3 = "<html><body><h1>No paragraph</h1></body></html>"

        self.assertEqual(get_first_paragraph_from_html(html1), "Paragraph 1")
        self.assertEqual(get_first_paragraph_from_html(html2), "Paragraph 2")
        self.assertEqual(get_first_paragraph_from_html(html3), "")

    def test_get_urls_from_html_absolute(self):
        input_url = "https://crawler-test.com"
        input_body = '<html><body><a href="https://crawler-test.com"><span>Boot.dev</span></a></body></html>'
        actual = get_urls_from_html(input_body, input_url)
        expected = ["https://crawler-test.com"]
        self.assertEqual(actual, expected)


    def test_get_urls_from_html_relative(self):
        input_url = "https://crawler-test.com"
        input_body = '<html><body><a href="/about">About</a></body></html>'
        actual = get_urls_from_html(input_body, input_url)
        expected = ["https://crawler-test.com/about"]
        self.assertEqual(actual, expected)

    def test_get_urls_from_html_no_links(self):
        input_url = "https://crawler-test.com"
        input_body = '<html><body><p>No links here</p></body></html>'
        actual = get_urls_from_html(input_body, input_url)
        expected = []
        self.assertEqual(actual, expected)

    def test_extract_page_data_basic(self):
        input_url = "https://crawler-test.com"
        input_body = '''<html><body>
            <h1>Test Title</h1>
            <p>This is the first paragraph.</p>
            <a href="/link1">Link 1</a>
            <img src="/image1.jpg" alt="Image 1">
        </body></html>'''
        actual = extract_page_data(input_body, input_url)
        expected = {
            "url": "https://crawler-test.com",
            "heading": "Test Title",
            "first_paragraph": "This is the first paragraph.",
            "outgoing_links": ["https://crawler-test.com/link1"],
            "image_urls": ["https://crawler-test.com/image1.jpg"]
        }
        self.assertEqual(actual, expected)

    def test_extract_page_data_additional(self):
        input_url = "https://example.com"
        input_body = '''<html><body>
            <h1>Sample Page</h1>
            <p>This is another test paragraph with some <a href="/nested-link">nested link</a>.</p>
            <img src="/img1.jpg" alt="First Image">
            <p>Second paragraph here.</p>
            <img src="/img2.png" alt="Second Image">
        </body></html>'''
        
        actual = extract_page_data(input_body, input_url)
        
        expected = {
            "url": "https://example.com",
            "heading": "Sample Page",
            "first_paragraph": "This is another test paragraph with some nested link.",
            "outgoing_links": ["https://example.com/nested-link"],
            "image_urls": ["https://example.com/img1.jpg", "https://example.com/img2.png"]
        }
        
        self.assertEqual(actual, expected)

    def test_extract_page_data_with_multiple_paragraphs(self):
        input_url = "https://another-example.com"
        input_body = '''<html><body>
            <h1>Multiple Paragraphs</h1>
            <p>This is the first paragraph.</p>
            <p>This is the second paragraph, which has <a href="/link2">another link</a>.</p>
            <img src="/image3.jpg" alt="Image 3">
            <p>This is the third paragraph.</p>
            <a href="/link3">Link 3</a>
        </body></html>'''

        actual = extract_page_data(input_body, input_url)

        expected = {
            "url": "https://another-example.com",
            "heading": "Multiple Paragraphs",
            "first_paragraph": "This is the first paragraph.",
            "outgoing_links": ["https://another-example.com/link2", "https://another-example.com/link3"],
            "image_urls": ["https://another-example.com/image3.jpg"]
        }

        self.assertEqual(actual, expected)

    def test_extract_page_data_no_heading_or_paragraph(self):
        input_url = "https://example.com"
        input_body = '''<html><body>
            <p>Only paragraph without heading.</p>
            <a href="/link1">Link 1</a>
            <img src="/image1.jpg" alt="Image 1">
        </body></html>'''

        actual = extract_page_data(input_body, input_url)

        expected = {
            "url": "https://example.com",
            "heading": "",
            "first_paragraph": "Only paragraph without heading.",
            "outgoing_links": ["https://example.com/link1"],
            "image_urls": ["https://example.com/image1.jpg"]
        }

        self.assertEqual(actual, expected)

    def test_extract_page_data_multiple_links_and_images(self):
        input_url = "https://example.com"
        input_body = '''<html><body>
            <h1>Sample Page with Multiple Links and Images</h1>
            <p>This is the first paragraph with a <a href="/link1">link</a>.</p>
            <p>This is the second paragraph with another <a href="/link2">link</a>.</p>
            <img src="/image1.jpg" alt="First Image">
            <img src="/image2.png" alt="Second Image">
        </body></html>'''

        actual = extract_page_data(input_body, input_url)

        expected = {
            "url": "https://example.com",
            "heading": "Sample Page with Multiple Links and Images",
            "first_paragraph": "This is the first paragraph with a link.",
            "outgoing_links": [
                "https://example.com/link1",
                "https://example.com/link2"
            ],
            "image_urls": [
                "https://example.com/image1.jpg",
                "https://example.com/image2.png"
            ]
        }

        self.assertEqual(actual, expected)

    
if __name__ == "__main__":
    unittest.main()