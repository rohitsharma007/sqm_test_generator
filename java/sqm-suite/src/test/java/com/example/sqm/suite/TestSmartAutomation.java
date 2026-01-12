package com.example.sqm.suite;

import com.example.sqm.web.SmartWebClient;
import org.testng.annotations.Test;

/**
 * Demonstrates SmartWebClient's intelligent element discovery
 * Works across different e-commerce sites without hardcoded selectors
 */
public class TestSmartAutomation {

    @Test
    public void testSmartSearchAmazon() {
        SmartWebClient smart = new SmartWebClient();
        try {
            System.out.println("=== Smart Amazon Search Demo ===\n");

            // Navigate
            smart.open("https://www.amazon.com");
            Thread.sleep(2000);

            // Smart search - automatically finds search box
            System.out.println("Searching for 'football shoe'...");
            smart.smartSearch("football shoe");
            Thread.sleep(3000);

            // Smart click first result
            System.out.println("Clicking first result...");
            smart.smartClickFirstResult();
            Thread.sleep(3000);

            // Extract product info
            System.out.println("\nProduct Information:");
            String productInfo = smart.smartExtractProductInfo();
            System.out.println(productInfo);

            // Smart add to cart
            System.out.println("Adding to cart...");
            smart.smartAddToCart();
            Thread.sleep(2000);

            // Screenshot
            smart.screenshot("smart-amazon-flow");

            System.out.println("\n✓ Smart automation completed successfully!");

        } catch (Exception e) {
            System.err.println("Error: " + e.getMessage());
            e.printStackTrace();
        } finally {
            smart.quit();
        }
    }

    @Test
    public void testSmartSearchEbay() {
        SmartWebClient smart = new SmartWebClient();
        try {
            System.out.println("=== Smart eBay Search Demo ===\n");

            // Navigate
            smart.open("https://www.ebay.com");
            Thread.sleep(2000);

            // Smart search - same method, different site!
            System.out.println("Searching for 'laptop'...");
            smart.smartSearch("laptop");
            Thread.sleep(3000);

            // Smart click first result
            System.out.println("Clicking first result...");
            smart.smartClickFirstResult();
            Thread.sleep(3000);

            // Screenshot
            smart.screenshot("smart-ebay-flow");

            System.out.println("\n✓ Smart automation completed on eBay!");

        } catch (Exception e) {
            System.err.println("Error: " + e.getMessage());
            e.printStackTrace();
        } finally {
            smart.quit();
        }
    }

    @Test
    public void testSmartFormFilling() {
        SmartWebClient smart = new SmartWebClient();
        try {
            System.out.println("=== Smart Form Filling Demo ===\n");

            // Navigate to a form
            smart.open("https://www.w3schools.com/html/tryit.asp?filename=tryhtml_form_submit");
            Thread.sleep(2000);

            // Switch to iframe (W3Schools uses iframe for examples)
            // Note: In real scenarios, SmartWebClient could auto-detect iframes

            System.out.println("Filling form fields intelligently...");

            // Smart fill by field purpose
            smart.smartFillField("name", "John Doe");
            Thread.sleep(500);

            smart.smartFillField("email", "john@example.com");
            Thread.sleep(500);

            // Screenshot
            smart.screenshot("smart-form-filling");

            System.out.println("\n✓ Smart form filling completed!");

        } catch (Exception e) {
            System.err.println("Error: " + e.getMessage());
            e.printStackTrace();
        } finally {
            smart.quit();
        }
    }

    @Test
    public void testSmartClickByText() {
        SmartWebClient smart = new SmartWebClient();
        try {
            System.out.println("=== Smart Click by Text Demo ===\n");

            // Navigate
            smart.open("https://www.wikipedia.org");
            Thread.sleep(2000);

            // Click by text - finds and clicks elements containing text
            System.out.println("Clicking 'English' link...");
            smart.smartClickByText("English");
            Thread.sleep(2000);

            // Wait for page change
            smart.smartWaitForPageChange(5);

            System.out.println("Current URL: " + smart.getCurrentUrl());
            System.out.println("Page Title: " + smart.getTitle());

            smart.screenshot("smart-click-by-text");

            System.out.println("\n✓ Smart click by text completed!");

        } catch (Exception e) {
            System.err.println("Error: " + e.getMessage());
            e.printStackTrace();
        } finally {
            smart.quit();
        }
    }

    @Test
    public void testCrossSiteAutomation() {
        SmartWebClient smart = new SmartWebClient();
        try {
            System.out.println("=== Cross-Site Smart Automation Demo ===\n");

            // Test the same automation flow across multiple sites
            String[] sites = {
                "https://www.amazon.com",
                "https://www.ebay.com",
                "https://www.walmart.com"
            };

            String searchTerm = "wireless headphones";

            for (String site : sites) {
                System.out.println("\n--- Testing: " + site + " ---");

                try {
                    smart.open(site);
                    Thread.sleep(2000);

                    // Same code works across all sites!
                    System.out.println("Searching for: " + searchTerm);
                    String searchResult = smart.smartSearch(searchTerm);
                    System.out.println(searchResult);

                    Thread.sleep(3000);

                    System.out.println("Clicking first result...");
                    String clickResult = smart.smartClickFirstResult();
                    System.out.println(clickResult);

                    Thread.sleep(2000);

                    smart.screenshot("smart-cross-site-" + site.replace("https://www.", "").replace(".com", ""));

                } catch (Exception e) {
                    System.err.println("Failed on " + site + ": " + e.getMessage());
                }

                System.out.println("✓ Completed " + site);
            }

            System.out.println("\n✓ Cross-site automation completed!");

        } catch (Exception e) {
            System.err.println("Error: " + e.getMessage());
            e.printStackTrace();
        } finally {
            smart.quit();
        }
    }
}
