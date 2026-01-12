package com.example.sqm.web;

import com.fasterxml.jackson.databind.ObjectMapper;

import java.io.FileWriter;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.util.List;
import java.util.Map;

/**
 * ScraperClient - High-level web scraping client with data export capabilities
 * Built on top of WebClient, provides convenient methods for common scraping scenarios
 * and data persistence (CSV, JSON)
 */
public class ScraperClient {
    private final WebClient webClient;
    private final ObjectMapper jsonMapper;

    public ScraperClient() {
        this.webClient = new WebClient();
        this.jsonMapper = new ObjectMapper();
    }

    public ScraperClient(WebClient webClient) {
        this.webClient = webClient;
        this.jsonMapper = new ObjectMapper();
    }

    // ========== NAVIGATION ==========

    public String open(String url) {
        return webClient.open(url);
    }

    public void quit() {
        webClient.quit();
    }

    // ========== SCRAPING OPERATIONS ==========

    /**
     * Scrape a list of items and save to JSON
     * @param url URL to scrape
     * @param itemSelector CSS selector for items
     * @param fields Map of field names to selectors
     * @param outputPath Output JSON file path
     * @return Status message
     */
    public String scrapeToJson(String url, String itemSelector, Map<String, String> fields, String outputPath) {
        try {
            webClient.open(url);
            Thread.sleep(1000); // Allow page to load

            List<Map<String, String>> data = webClient.extractStructuredData(itemSelector, fields);

            Path path = Paths.get(outputPath);
            Files.createDirectories(path.getParent());

            jsonMapper.writerWithDefaultPrettyPrinter().writeValue(path.toFile(), data);

            return "SCRAPED:" + data.size() + " items to " + outputPath;
        } catch (Exception e) {
            return "SCRAPE_ERROR:" + e.getMessage();
        }
    }

    /**
     * Scrape a table and save to CSV
     * @param url URL to scrape
     * @param tableSelector CSS selector for table
     * @param outputPath Output CSV file path
     * @return Status message
     */
    public String scrapeTableToCsv(String url, String tableSelector, String outputPath) {
        try {
            webClient.open(url);
            Thread.sleep(1000); // Allow page to load

            List<Map<String, String>> tableData = webClient.extractTable(tableSelector);

            if (tableData.isEmpty()) {
                return "SCRAPE_ERROR:No data found";
            }

            Path path = Paths.get(outputPath);
            Files.createDirectories(path.getParent());

            writeCsv(tableData, outputPath);

            return "SCRAPED:" + tableData.size() + " rows to " + outputPath;
        } catch (Exception e) {
            return "SCRAPE_ERROR:" + e.getMessage();
        }
    }

    /**
     * Scrape links from a page
     * @param url URL to scrape
     * @param linkSelector CSS selector for links
     * @return List of URLs
     */
    public List<String> scrapeLinks(String url, String linkSelector) {
        webClient.open(url);
        try {
            Thread.sleep(1000);
        } catch (InterruptedException ignored) {}
        return webClient.extractLinks(linkSelector);
    }

    /**
     * Scrape images from a page
     * @param url URL to scrape
     * @param imageSelector CSS selector for images
     * @return List of image URLs
     */
    public List<String> scrapeImages(String url, String imageSelector) {
        webClient.open(url);
        try {
            Thread.sleep(1000);
        } catch (InterruptedException ignored) {}
        return webClient.extractImages(imageSelector);
    }

    /**
     * Scrape text content from multiple elements
     * @param url URL to scrape
     * @param textSelector CSS selector for text elements
     * @return List of text content
     */
    public List<String> scrapeText(String url, String textSelector) {
        webClient.open(url);
        try {
            Thread.sleep(1000);
        } catch (InterruptedException ignored) {}
        return webClient.extractAllText(textSelector);
    }

    // ========== DATA EXPORT UTILITIES ==========

    /**
     * Export data to JSON file
     * @param data List of maps to export
     * @param outputPath Output file path
     * @return Status message
     */
    public String exportToJson(List<Map<String, String>> data, String outputPath) {
        try {
            Path path = Paths.get(outputPath);
            Files.createDirectories(path.getParent());

            jsonMapper.writerWithDefaultPrettyPrinter().writeValue(path.toFile(), data);

            return "EXPORTED:" + data.size() + " items to " + outputPath;
        } catch (IOException e) {
            return "EXPORT_ERROR:" + e.getMessage();
        }
    }

    /**
     * Export data to CSV file
     * @param data List of maps to export
     * @param outputPath Output file path
     * @return Status message
     */
    public String exportToCsv(List<Map<String, String>> data, String outputPath) {
        try {
            Path path = Paths.get(outputPath);
            Files.createDirectories(path.getParent());

            writeCsv(data, outputPath);

            return "EXPORTED:" + data.size() + " rows to " + outputPath;
        } catch (IOException e) {
            return "EXPORT_ERROR:" + e.getMessage();
        }
    }

    /**
     * Write data to CSV file
     * @param data List of maps representing rows
     * @param filePath Output file path
     * @throws IOException If write fails
     */
    private void writeCsv(List<Map<String, String>> data, String filePath) throws IOException {
        if (data.isEmpty()) {
            throw new IOException("No data to write");
        }

        try (FileWriter writer = new FileWriter(filePath)) {
            // Write headers
            Map<String, String> firstRow = data.get(0);
            String headers = String.join(",", firstRow.keySet());
            writer.write(headers + "\n");

            // Write rows
            for (Map<String, String> row : data) {
                StringBuilder line = new StringBuilder();
                int i = 0;
                for (String value : row.values()) {
                    if (i > 0) line.append(",");
                    // Escape CSV values
                    String escaped = value != null ? value.replace("\"", "\"\"") : "";
                    if (escaped.contains(",") || escaped.contains("\"") || escaped.contains("\n")) {
                        escaped = "\"" + escaped + "\"";
                    }
                    line.append(escaped);
                    i++;
                }
                writer.write(line.toString() + "\n");
            }
        }
    }

    /**
     * Get the underlying WebClient for direct access to low-level methods
     * @return WebClient instance
     */
    public WebClient getWebClient() {
        return webClient;
    }
}
