package com.example.sqm.suite;

import com.example.sqm.web.ScraperClient;
import org.testng.annotations.Test;

import java.util.HashMap;
import java.util.List;
import java.util.Map;

/**
 * Example test demonstrating product scraping with JSON export
 * Scrapes product information from a demo e-commerce site
 */
public class TestScrapingProducts {

    @Test
    public void scrapeProductsToJson() {
        ScraperClient scraper = new ScraperClient();
        try {
            System.out.println("=== Product Scraping Demo ===");

            // Define what data to extract from each product
            Map<String, String> fields = new HashMap<>();
            fields.put("name", ".product-name");
            fields.put("price", ".price");
            fields.put("description", ".product-description");

            // Scrape products and save to JSON
            String result = scraper.scrapeToJson(
                "https://demo.opencart.com/",
                ".product-thumb",  // Product container selector
                fields,
                "target/scraped-data/products.json"
            );

            System.out.println("\nResult: " + result);
            System.out.println("Data saved to: target/scraped-data/products.json");

            // Take screenshot
            scraper.getWebClient().screenshot("product-scraping-demo");

        } catch (Exception e) {
            System.err.println("Error: " + e.getMessage());
            e.printStackTrace();
        } finally {
            scraper.quit();
        }
    }

    @Test
    public void scrapeLinksCsv() {
        ScraperClient scraper = new ScraperClient();
        try {
            System.out.println("=== Link Scraping Demo ===");

            // Scrape all navigation links
            List<String> links = scraper.scrapeLinks(
                "https://demo.opencart.com/",
                "nav a"  // All links in navigation
            );

            System.out.println("\nFound " + links.size() + " links:");
            int count = 0;
            for (String link : links) {
                System.out.println("  - " + link);
                count++;
                if (count >= 10) {
                    System.out.println("  ... (" + (links.size() - 10) + " more links)");
                    break;
                }
            }

        } catch (Exception e) {
            System.err.println("Error: " + e.getMessage());
            e.printStackTrace();
        } finally {
            scraper.quit();
        }
    }
}
