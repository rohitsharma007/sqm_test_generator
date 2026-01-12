package com.example.sqm.suite;

import com.example.sqm.web.WebClient;
import org.testng.annotations.Test;

import java.util.List;
import java.util.Map;

/**
 * Example test demonstrating table scraping capabilities
 * Scrapes data from W3Schools HTML table example
 */
public class TestScrapingTable {

    @Test
    public void scrapeTableData() {
        WebClient web = new WebClient();
        try {
            System.out.println("=== Table Scraping Demo ===");

            // Navigate to a page with a table
            web.open("https://www.w3schools.com/html/html_tables.asp");
            Thread.sleep(2000); // Allow page to load

            // Scrape the first table on the page
            System.out.println("\n--- Extracting table data ---");
            List<Map<String, String>> tableData = web.extractTable("#customers");

            // Display scraped data
            System.out.println("\nScraped " + tableData.size() + " rows:");
            int rowNum = 1;
            for (Map<String, String> row : tableData) {
                System.out.println("\nRow " + rowNum + ":");
                for (Map.Entry<String, String> entry : row.entrySet()) {
                    System.out.println("  " + entry.getKey() + ": " + entry.getValue());
                }
                rowNum++;
                if (rowNum > 5) { // Limit output for demo
                    System.out.println("\n... (" + (tableData.size() - 5) + " more rows)");
                    break;
                }
            }

            // Take screenshot
            web.screenshot("table-scraping-demo");

        } catch (Exception e) {
            System.err.println("Error: " + e.getMessage());
            e.printStackTrace();
        } finally {
            web.quit();
        }
    }
}
