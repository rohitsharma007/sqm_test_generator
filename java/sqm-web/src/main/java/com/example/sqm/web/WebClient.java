package com.example.sqm.web;

import io.github.bonigarcia.wdm.WebDriverManager;
import org.openqa.selenium.By;
import org.openqa.selenium.Keys;
import org.openqa.selenium.OutputType;
import org.openqa.selenium.TakesScreenshot;
import org.openqa.selenium.WebDriver;
import org.openqa.selenium.WebElement;
import org.openqa.selenium.chrome.ChromeDriver;
import org.openqa.selenium.chrome.ChromeOptions;
import org.openqa.selenium.support.ui.ExpectedConditions;
import org.openqa.selenium.support.ui.WebDriverWait;

import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.time.Duration;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.stream.Collectors;

public class WebClient {
    private final WebDriver driver;
    private final WebDriverWait wait;

    public WebClient() {
        WebDriverManager.chromedriver().setup();
        ChromeOptions options = new ChromeOptions();
        // Headed mode: ensure no --headless flag
        options.addArguments("--start-maximized");
        this.driver = new ChromeDriver(options);
        this.wait = new WebDriverWait(driver, Duration.ofSeconds(15));
    }

    public String open(String pathOrUrl) {
        driver.get(pathOrUrl);
        return "OPEN:" + pathOrUrl;
    }

    public String click(String cssSelector) {
        WebElement el = wait.until(ExpectedConditions.elementToBeClickable(By.cssSelector(cssSelector)));
        el.click();
        return "CLICK:" + cssSelector;
    }

    public String tryClick(String cssSelector) {
        try {
            return click(cssSelector);
        } catch (Exception e) {
            return "TRY_CLICK:" + cssSelector + ":MISS";
        }
    }

    public String tryClickXpath(String xpath) {
        try {
            WebElement el = wait.until(ExpectedConditions.elementToBeClickable(By.xpath(xpath)));
            el.click();
            return "CLICK_XPATH:" + xpath;
        } catch (Exception e) {
            return "TRY_CLICK_XPATH:" + xpath + ":MISS";
        }
    }

    public String type(String cssSelector, String text) {
        WebElement el = wait.until(ExpectedConditions.visibilityOfElementLocated(By.cssSelector(cssSelector)));
        el.clear();
        el.sendKeys(text);
        return "TYPE:" + cssSelector + ":" + text;
    }

    public String pressEnter(String cssSelector) {
        WebElement el = wait.until(ExpectedConditions.visibilityOfElementLocated(By.cssSelector(cssSelector)));
        el.sendKeys(Keys.ENTER);
        return "ENTER:" + cssSelector;
    }

    public String waitForVisible(String cssSelector) {
        wait.until(ExpectedConditions.visibilityOfElementLocated(By.cssSelector(cssSelector)));
        return "WAIT_VISIBLE:" + cssSelector;
    }

    public String waitForVisibleXpath(String xpath) {
        wait.until(ExpectedConditions.visibilityOfElementLocated(By.xpath(xpath)));
        return "WAIT_VISIBLE_XPATH:" + xpath;
    }

    public String assertText(String cssSelector, String expected) {
        WebElement el = wait.until(ExpectedConditions.visibilityOfElementLocated(By.cssSelector(cssSelector)));
        String actual = el.getText();
        if (!actual.contains(expected)) {
            throw new AssertionError("Expected text to contain '" + expected + "' but was '" + actual + "'");
        }
        return "ASSERT_TEXT:" + cssSelector + ":" + expected;
    }

    public String screenshot(String name) {
        try {
            Path target = Paths.get("target").resolve("screenshots")
                    .resolve(name.endsWith(".png") ? name : name + ".png");
            Files.createDirectories(target.getParent());
            byte[] data = ((TakesScreenshot) driver).getScreenshotAs(OutputType.BYTES);
            Files.write(target, data);
            return "SCREENSHOT:" + target.toAbsolutePath();
        } catch (Exception e) {
            return "SCREENSHOT_ERROR:" + e.getMessage();
        }
    }

    public String login(String user, String pass) {
        return "LOGIN:" + user; // left as framework convenience; specific flows live in tests
    }

    public String logout() {
        return "LOGOUT";
    }

    public String navigate(String path) {
        driver.navigate().to(path);
        return "NAVIGATE:" + path;
    }

    public String getCurrentUrl() {
        try {
            return driver.getCurrentUrl();
        } catch (Exception e) {
            return "URL_ERROR:" + e.getMessage();
        }
    }

    public String getTitle() {
        try {
            return driver.getTitle();
        } catch (Exception e) {
            return "TITLE_ERROR:" + e.getMessage();
        }
    }

    public void quit() {
        try { driver.quit(); } catch (Exception ignored) {}
    }

    // ========== WEB SCRAPING METHODS ==========

    /**
     * Extract text content from a single element
     * @param cssSelector CSS selector for the element
     * @return Extracted text or error message
     */
    public String extractText(String cssSelector) {
        try {
            WebElement el = wait.until(ExpectedConditions.presenceOfElementLocated(By.cssSelector(cssSelector)));
            return el.getText();
        } catch (Exception e) {
            return "EXTRACT_ERROR:" + e.getMessage();
        }
    }

    /**
     * Extract text content from multiple elements
     * @param cssSelector CSS selector for the elements
     * @return List of extracted text values
     */
    public List<String> extractAllText(String cssSelector) {
        try {
            List<WebElement> elements = driver.findElements(By.cssSelector(cssSelector));
            return elements.stream()
                    .map(WebElement::getText)
                    .filter(text -> text != null && !text.trim().isEmpty())
                    .collect(Collectors.toList());
        } catch (Exception e) {
            List<String> error = new ArrayList<>();
            error.add("EXTRACT_ERROR:" + e.getMessage());
            return error;
        }
    }

    /**
     * Extract attribute value from an element
     * @param cssSelector CSS selector for the element
     * @param attribute Attribute name (e.g., "href", "src", "class")
     * @return Attribute value or error message
     */
    public String extractAttribute(String cssSelector, String attribute) {
        try {
            WebElement el = wait.until(ExpectedConditions.presenceOfElementLocated(By.cssSelector(cssSelector)));
            String value = el.getAttribute(attribute);
            return value != null ? value : "";
        } catch (Exception e) {
            return "EXTRACT_ERROR:" + e.getMessage();
        }
    }

    /**
     * Extract all links (href attributes) from anchor tags
     * @param cssSelector CSS selector for anchor elements (e.g., "a", ".nav a")
     * @return List of URLs
     */
    public List<String> extractLinks(String cssSelector) {
        try {
            List<WebElement> elements = driver.findElements(By.cssSelector(cssSelector));
            return elements.stream()
                    .map(el -> el.getAttribute("href"))
                    .filter(href -> href != null && !href.trim().isEmpty())
                    .collect(Collectors.toList());
        } catch (Exception e) {
            List<String> error = new ArrayList<>();
            error.add("EXTRACT_ERROR:" + e.getMessage());
            return error;
        }
    }

    /**
     * Extract all image sources from img tags
     * @param cssSelector CSS selector for image elements (e.g., "img", ".gallery img")
     * @return List of image URLs
     */
    public List<String> extractImages(String cssSelector) {
        try {
            List<WebElement> elements = driver.findElements(By.cssSelector(cssSelector));
            return elements.stream()
                    .map(el -> el.getAttribute("src"))
                    .filter(src -> src != null && !src.trim().isEmpty())
                    .collect(Collectors.toList());
        } catch (Exception e) {
            List<String> error = new ArrayList<>();
            error.add("EXTRACT_ERROR:" + e.getMessage());
            return error;
        }
    }

    /**
     * Extract table data into a list of maps (each row as a map)
     * @param tableSelector CSS selector for the table element
     * @return List of rows, where each row is a map of column headers to cell values
     */
    public List<Map<String, String>> extractTable(String tableSelector) {
        List<Map<String, String>> tableData = new ArrayList<>();
        try {
            WebElement table = wait.until(ExpectedConditions.presenceOfElementLocated(By.cssSelector(tableSelector)));

            // Extract headers
            List<WebElement> headerElements = table.findElements(By.cssSelector("thead th, thead td"));
            if (headerElements.isEmpty()) {
                // Try first row as headers
                headerElements = table.findElements(By.cssSelector("tr:first-child th, tr:first-child td"));
            }

            List<String> headers = headerElements.stream()
                    .map(WebElement::getText)
                    .collect(Collectors.toList());

            if (headers.isEmpty()) {
                // Generate default headers
                int colCount = table.findElements(By.cssSelector("tr:first-child td")).size();
                for (int i = 0; i < colCount; i++) {
                    headers.add("Column" + (i + 1));
                }
            }

            // Extract rows
            List<WebElement> rows = table.findElements(By.cssSelector("tbody tr"));
            if (rows.isEmpty()) {
                // Try all rows except first (if first was used as header)
                rows = table.findElements(By.cssSelector("tr"));
                if (!rows.isEmpty() && !headerElements.isEmpty()) {
                    rows = rows.subList(1, rows.size());
                }
            }

            for (WebElement row : rows) {
                List<WebElement> cells = row.findElements(By.cssSelector("td, th"));
                if (cells.isEmpty()) continue;

                Map<String, String> rowData = new HashMap<>();
                for (int i = 0; i < cells.size() && i < headers.size(); i++) {
                    rowData.put(headers.get(i), cells.get(i).getText());
                }
                tableData.add(rowData);
            }

        } catch (Exception e) {
            Map<String, String> error = new HashMap<>();
            error.put("ERROR", e.getMessage());
            tableData.add(error);
        }
        return tableData;
    }

    /**
     * Extract structured data from multiple elements with multiple attributes
     * @param itemSelector CSS selector for items (e.g., ".product")
     * @param fields Map of field names to CSS selectors relative to each item
     * @return List of maps containing extracted data for each item
     */
    public List<Map<String, String>> extractStructuredData(String itemSelector, Map<String, String> fields) {
        List<Map<String, String>> results = new ArrayList<>();
        try {
            List<WebElement> items = driver.findElements(By.cssSelector(itemSelector));

            for (WebElement item : items) {
                Map<String, String> itemData = new HashMap<>();
                for (Map.Entry<String, String> field : fields.entrySet()) {
                    try {
                        WebElement fieldElement = item.findElement(By.cssSelector(field.getValue()));
                        itemData.put(field.getKey(), fieldElement.getText());
                    } catch (Exception e) {
                        itemData.put(field.getKey(), "");
                    }
                }
                results.add(itemData);
            }

        } catch (Exception e) {
            Map<String, String> error = new HashMap<>();
            error.put("ERROR", e.getMessage());
            results.add(error);
        }
        return results;
    }

    /**
     * Extract all text content from the entire page
     * @return Page text content
     */
    public String extractPageText() {
        try {
            return driver.findElement(By.tagName("body")).getText();
        } catch (Exception e) {
            return "EXTRACT_ERROR:" + e.getMessage();
        }
    }

    /**
     * Count elements matching a selector
     * @param cssSelector CSS selector
     * @return Count of matching elements
     */
    public int countElements(String cssSelector) {
        try {
            return driver.findElements(By.cssSelector(cssSelector)).size();
        } catch (Exception e) {
            return -1;
        }
    }
}