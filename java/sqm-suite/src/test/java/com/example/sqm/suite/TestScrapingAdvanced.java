package com.example.sqm.suite;

import com.example.sqm.web.WebClient;
import org.testng.annotations.Test;

import java.util.HashMap;
import java.util.List;
import java.util.Map;

/**
 * Advanced scraping examples demonstrating various scraping methods
 */
public class TestScrapingAdvanced {

    @Test
    public void scrapeImagesAndText() {
        WebClient web = new WebClient();
        try {
            System.out.println("=== Advanced Scraping Demo ===");

            web.open("https://www.wikipedia.org/");
            Thread.sleep(2000);

            // Extract text from specific elements
            System.out.println("\n--- Extracting text content ---");
            List<String> headings = web.extractAllText("h1, h2");
            System.out.println("Found " + headings.size() + " headings:");
            for (int i = 0; i < Math.min(5, headings.size()); i++) {
                System.out.println("  - " + headings.get(i));
            }

            // Extract image URLs
            System.out.println("\n--- Extracting image URLs ---");
            List<String> images = web.extractImages("img");
            System.out.println("Found " + images.size() + " images");
            for (int i = 0; i < Math.min(3, images.size()); i++) {
                System.out.println("  - " + images.get(i));
            }

            // Extract links
            System.out.println("\n--- Extracting links ---");
            List<String> links = web.extractLinks("a");
            System.out.println("Found " + links.size() + " links");

            // Count elements
            System.out.println("\n--- Element counts ---");
            System.out.println("Total paragraphs: " + web.countElements("p"));
            System.out.println("Total divs: " + web.countElements("div"));
            System.out.println("Total links: " + web.countElements("a"));

            // Take screenshot
            web.screenshot("advanced-scraping-demo");

        } catch (Exception e) {
            System.err.println("Error: " + e.getMessage());
            e.printStackTrace();
        } finally {
            web.quit();
        }
    }

    @Test
    public void scrapeStructuredData() {
        WebClient web = new WebClient();
        try {
            System.out.println("=== Structured Data Scraping Demo ===");

            web.open("https://books.toscrape.com/");
            Thread.sleep(2000);

            // Define fields to extract from each book
            Map<String, String> fields = new HashMap<>();
            fields.put("title", "h3 a");
            fields.put("price", ".price_color");
            fields.put("availability", ".availability");

            // Extract structured data
            System.out.println("\n--- Extracting book data ---");
            List<Map<String, String>> books = web.extractStructuredData(".product_pod", fields);

            System.out.println("Found " + books.size() + " books:");
            for (int i = 0; i < Math.min(5, books.size()); i++) {
                Map<String, String> book = books.get(i);
                System.out.println("\nBook " + (i + 1) + ":");
                System.out.println("  Title: " + book.get("title"));
                System.out.println("  Price: " + book.get("price"));
                System.out.println("  Availability: " + book.get("availability"));
            }

            if (books.size() > 5) {
                System.out.println("\n... (" + (books.size() - 5) + " more books)");
            }

            // Take screenshot
            web.screenshot("structured-data-scraping-demo");

        } catch (Exception e) {
            System.err.println("Error: " + e.getMessage());
            e.printStackTrace();
        } finally {
            web.quit();
        }
    }

    @Test
    public void scrapeWithAttributes() {
        WebClient web = new WebClient();
        try {
            System.out.println("=== Attribute Scraping Demo ===");

            web.open("https://www.example.com/");
            Thread.sleep(1500);

            // Extract specific attributes
            System.out.println("\n--- Extracting page metadata ---");

            // Get page title using native method
            String title = web.getTitle();
            System.out.println("Page title: " + title);

            // Get current URL
            String url = web.getCurrentUrl();
            System.out.println("Current URL: " + url);

            // Extract page text
            String pageText = web.extractPageText();
            System.out.println("Page text length: " + pageText.length() + " characters");
            System.out.println("First 200 characters: " +
                pageText.substring(0, Math.min(200, pageText.length())) + "...");

        } catch (Exception e) {
            System.err.println("Error: " + e.getMessage());
            e.printStackTrace();
        } finally {
            web.quit();
        }
    }
}
