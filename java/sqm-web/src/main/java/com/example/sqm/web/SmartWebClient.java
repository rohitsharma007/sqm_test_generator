package com.example.sqm.web;

import org.openqa.selenium.By;
import org.openqa.selenium.WebElement;
import org.openqa.selenium.NoSuchElementException;

import java.util.List;
import java.util.ArrayList;
import java.util.Arrays;

/**
 * SmartWebClient - Intelligent web automation client with adaptive element discovery
 *
 * Provides high-level methods that automatically discover elements based on semantic purpose
 * Uses multiple fallback strategies to find elements even when selectors change
 */
public class SmartWebClient extends WebClient {

    public SmartWebClient() {
        super();
    }

    /**
     * Smart search - automatically finds and uses search functionality on any site
     * @param searchTerm What to search for
     * @return Status message
     */
    public String smartSearch(String searchTerm) {
        // Strategy 1: Try common search input selectors
        String[] searchSelectors = {
            "input[type='search']",
            "#search",
            "#searchbox",
            "#search-box",
            "input[name='q']",
            "input[name='search']",
            "input[name='query']",
            "input[placeholder*='Search' i]",
            "input[placeholder*='search' i]",
            "input[aria-label*='Search' i]",
            "[name='field-keywords']",  // Amazon
            "#gh-ac",  // eBay
            "#global-search-input",  // Walmart
        };

        for (String selector : searchSelectors) {
            try {
                type(selector, searchTerm);
                System.out.println("✓ Found search input using: " + selector);

                // Try to submit search
                smartSubmitSearch(selector);
                return "SMART_SEARCH:" + searchTerm;
            } catch (Exception e) {
                continue;
            }
        }

        return "SMART_SEARCH:FAILED:Could not find search input";
    }

    /**
     * Smart submit search - tries multiple ways to submit a search
     */
    private void smartSubmitSearch(String inputSelector) {
        // Strategy 1: Press Enter
        try {
            pressEnter(inputSelector);
            Thread.sleep(1000);
            return;
        } catch (Exception e) {
            // Continue to next strategy
        }

        // Strategy 2: Find and click search button
        String[] searchButtonSelectors = {
            "button[type='submit']",
            "input[type='submit']",
            "button:contains('Search')",
            "#nav-search-submit-button",  // Amazon
            "#gh-btn",  // eBay
            "button[aria-label*='Search' i]",
        };

        for (String selector : searchButtonSelectors) {
            try {
                click(selector);
                Thread.sleep(1000);
                return;
            } catch (Exception e) {
                continue;
            }
        }
    }

    /**
     * Smart click on first search result
     * @return Status message
     */
    public String smartClickFirstResult() {
        // Common selectors for first search result
        String[] resultSelectors = {
            ".s-result-item h2 a",  // Amazon
            ".s-item__link",  // eBay
            "[data-item-id] a",  // Walmart
            ".search-result-link",
            ".product-item:first-child a",
            ".search-results .item:first-child a",
            "article:first-child a",
            ".product:first-child a",
        };

        for (String selector : resultSelectors) {
            try {
                waitForVisible(selector);
                click(selector);
                System.out.println("✓ Clicked first result using: " + selector);
                Thread.sleep(2000);
                return "SMART_CLICK:FIRST_RESULT";
            } catch (Exception e) {
                continue;
            }
        }

        return "SMART_CLICK:FAILED:Could not find first result";
    }

    /**
     * Smart add to cart - finds and clicks add to cart button
     * @return Status message
     */
    public String smartAddToCart() {
        // Common add to cart button selectors
        String[] cartSelectors = {
            "#add-to-cart-button",  // Amazon
            "#isCartBtn_btn",  // eBay
            "button[data-automation-id='add-to-cart']",  // Walmart
            "button:contains('Add to Cart')",
            "button:contains('Add to Bag')",
            "[name='add-to-cart']",
            ".add-to-cart-button",
            "#addToCart",
            ".btn-add-to-cart",
        };

        for (String selector : cartSelectors) {
            try {
                waitForVisible(selector);
                click(selector);
                System.out.println("✓ Added to cart using: " + selector);
                Thread.sleep(2000);
                return "SMART_ADD_TO_CART";
            } catch (Exception e) {
                continue;
            }
        }

        return "SMART_ADD_TO_CART:FAILED:Could not find add to cart button";
    }

    /**
     * Smart checkout - finds and clicks checkout/proceed button
     * @return Status message
     */
    public String smartCheckout() {
        // Common checkout button selectors
        String[] checkoutSelectors = {
            "#sc-buy-box-ptc-button",  // Amazon
            ".proceed-to-checkout",
            "button:contains('Checkout')",
            "button:contains('Proceed')",
            "a:contains('Checkout')",
            "#checkout-button",
            "[data-test='checkout-button']",
        };

        for (String selector : checkoutSelectors) {
            try {
                waitForVisible(selector);
                click(selector);
                System.out.println("✓ Clicked checkout using: " + selector);
                Thread.sleep(2000);
                return "SMART_CHECKOUT";
            } catch (Exception e) {
                continue;
            }
        }

        return "SMART_CHECKOUT:FAILED:Could not find checkout button";
    }

    /**
     * Smart login - finds and clicks login/sign-in button
     * @return Status message
     */
    public String smartClickLogin() {
        String[] loginSelectors = {
            "#nav-link-accountList",  // Amazon
            "a:contains('Sign in')",
            "a:contains('Login')",
            "a:contains('Log in')",
            ".sign-in",
            "#signin",
            "[data-test='signin-link']",
        };

        for (String selector : loginSelectors) {
            try {
                click(selector);
                System.out.println("✓ Clicked login using: " + selector);
                Thread.sleep(1500);
                return "SMART_LOGIN_CLICK";
            } catch (Exception e) {
                continue;
            }
        }

        return "SMART_LOGIN_CLICK:FAILED";
    }

    /**
     * Smart form fill - intelligently fills a form based on field purposes
     * @param fieldPurpose Purpose of field (email, password, name, etc.)
     * @param value Value to enter
     * @return Status message
     */
    public String smartFillField(String fieldPurpose, String value) {
        String purposeLower = fieldPurpose.toLowerCase();
        List<String> selectors = new ArrayList<>();

        // Build selectors based on purpose
        if (purposeLower.contains("email")) {
            selectors.addAll(Arrays.asList(
                "input[type='email']",
                "input[name='email']",
                "#email",
                "input[placeholder*='email' i]"
            ));
        } else if (purposeLower.contains("password")) {
            selectors.addAll(Arrays.asList(
                "input[type='password']",
                "input[name='password']",
                "#password",
                "input[placeholder*='password' i]"
            ));
        } else if (purposeLower.contains("name") || purposeLower.contains("username")) {
            selectors.addAll(Arrays.asList(
                "input[name='username']",
                "input[name='name']",
                "#username",
                "#name",
                "input[placeholder*='name' i]"
            ));
        } else if (purposeLower.contains("phone")) {
            selectors.addAll(Arrays.asList(
                "input[type='tel']",
                "input[name='phone']",
                "#phone",
                "input[placeholder*='phone' i]"
            ));
        } else {
            // Generic fallback
            selectors.add("input[name='" + fieldPurpose + "']");
            selectors.add("#" + fieldPurpose);
        }

        for (String selector : selectors) {
            try {
                type(selector, value);
                System.out.println("✓ Filled " + fieldPurpose + " using: " + selector);
                return "SMART_FILL:" + fieldPurpose;
            } catch (Exception e) {
                continue;
            }
        }

        return "SMART_FILL:FAILED:" + fieldPurpose;
    }

    /**
     * Smart click by text - finds and clicks element containing specific text
     * @param text Text to search for
     * @return Status message
     */
    public String smartClickByText(String text) {
        // Try buttons first
        try {
            String xpath = String.format("//button[contains(text(), '%s')]", text);
            waitForVisibleXpath(xpath);
            tryClickXpath(xpath);
            return "SMART_CLICK_TEXT:" + text;
        } catch (Exception e) {
            // Continue
        }

        // Try links
        try {
            String xpath = String.format("//a[contains(text(), '%s')]", text);
            waitForVisibleXpath(xpath);
            tryClickXpath(xpath);
            return "SMART_CLICK_TEXT:" + text;
        } catch (Exception e) {
            // Continue
        }

        // Try any clickable element
        try {
            String xpath = String.format("//*[contains(text(), '%s')]", text);
            waitForVisibleXpath(xpath);
            tryClickXpath(xpath);
            return "SMART_CLICK_TEXT:" + text;
        } catch (Exception e) {
            return "SMART_CLICK_TEXT:FAILED:" + text;
        }
    }

    /**
     * Smart wait for page transition - waits for URL to change or new content to load
     * @param timeoutSeconds Max time to wait
     * @return Status message
     */
    public String smartWaitForPageChange(int timeoutSeconds) {
        String currentUrl = getCurrentUrl();

        try {
            for (int i = 0; i < timeoutSeconds * 2; i++) {
                Thread.sleep(500);
                String newUrl = getCurrentUrl();
                if (!newUrl.equals(currentUrl)) {
                    System.out.println("✓ Page changed: " + newUrl);
                    return "SMART_WAIT:PAGE_CHANGED";
                }
            }
        } catch (Exception e) {
            // Timeout
        }

        return "SMART_WAIT:TIMEOUT";
    }

    /**
     * Smart extract product info - extracts common product information
     * @return Product info as string
     */
    public String smartExtractProductInfo() {
        StringBuilder info = new StringBuilder();

        // Try to extract title
        String[] titleSelectors = {
            "#productTitle",  // Amazon
            "h1.product-title",
            ".product-name",
            "h1",
        };

        for (String selector : titleSelectors) {
            try {
                String title = extractText(selector);
                if (title != null && !title.startsWith("EXTRACT_ERROR")) {
                    info.append("Title: ").append(title).append("\n");
                    break;
                }
            } catch (Exception e) {
                continue;
            }
        }

        // Try to extract price
        String[] priceSelectors = {
            ".a-price-whole",  // Amazon
            ".price",
            "[data-price]",
            ".product-price",
        };

        for (String selector : priceSelectors) {
            try {
                String price = extractText(selector);
                if (price != null && !price.startsWith("EXTRACT_ERROR")) {
                    info.append("Price: ").append(price).append("\n");
                    break;
                }
            } catch (Exception e) {
                continue;
            }
        }

        return info.length() > 0 ? info.toString() : "Could not extract product info";
    }
}
