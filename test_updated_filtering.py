#!/usr/bin/env python3
"""
Updated test script for the customized filtering functionality
"""

import pandas as pd
import sys
import os

def test_updated_filtering():
    """Test the updated filtering logic with actual data"""
    print("🚀 TESTING UPDATED FILTERING FUNCTIONALITY")
    print("=" * 60)
    
    # Load the data
    df = pd.read_excel('final_dataset_with_region_product_enhanced.xlsx')
    print(f"✅ Loaded {len(df)} issues")
    
    # Test the updated detection logic
    print("\n🔍 TESTING UPDATED DETECTION LOGIC:")
    
    # Test first 20 rows for detailed analysis
    test_df = df.head(20)
    
    system_results = {"CMS": 0, "WFS": 0, "Ascent": 0, "Other": 0}
    region_results = {}
    product_results = {}
    
    for idx, row in test_df.iterrows():
        summary = str(row.get('Summary', '')).upper()
        description = str(row.get('Detailed Description', '')).upper()
        combined_text = f"{summary} {description}"
        
        # System detection
        if "CMS" in combined_text:
            system = "CMS"
        elif "WFS" in combined_text:
            system = "WFS"
        elif "ASCENT" in combined_text:
            system = "Ascent"
        else:
            system = "Other"
        system_results[system] += 1
        
        # Region detection (use explicit data first)
        explicit_region = str(row.get('Region', '')).upper()
        if explicit_region and explicit_region not in ["NAN", "NONE", ""]:
            region = explicit_region
        else:
            # Fallback detection
            if any(region in summary for region in ["DFS INDIA", "INDIA"]):
                region = "DFS India"
            elif any(region in summary for region in ["MB THAILAND", "THAILAND"]):
                region = "MB Thailand"
            elif any(region in summary for region in ["MB AU", "AUSTRALIA"]):
                region = "MB AU"
            else:
                region = "Unknown"
        
        region_results[region] = region_results.get(region, 0) + 1
        
        # Product detection (use explicit data first)
        explicit_product = str(row.get('Product', '')).upper()
        if explicit_product and explicit_product not in ["NAN", "NONE", ""]:
            product = explicit_product
        else:
            # Fallback detection
            if any(product in combined_text for product in ["RETAIL"]):
                product = "Retail"
            elif any(product in combined_text for product in ["WHOLESALE"]):
                product = "Wholesale"
            elif any(product in combined_text for product in ["COMPLETE SUITE"]):
                product = "Complete Suite"
            else:
                product = "Core Platform"
        
        product_results[product] = product_results.get(product, 0) + 1
        
        # Show sample detection
        if idx < 5:  # Show first 5 examples
            print(f"\n📋 Issue {idx + 1}: {row.get('Issue Key', 'N/A')}")
            print(f"   Summary: {summary[:50]}...")
            print(f"   Detected System: {system}")
            print(f"   Detected Region: {region}")
            print(f"   Detected Product: {product}")
    
    print(f"\n📊 SYSTEM DETECTION RESULTS:")
    for system, count in system_results.items():
        print(f"   {system}: {count} issues")
    
    print(f"\n🌍 REGION DETECTION RESULTS:")
    for region, count in region_results.items():
        print(f"   {region}: {count} issues")
    
    print(f"\n📱 PRODUCT DETECTION RESULTS:")
    for product, count in product_results.items():
        print(f"   {product}: {count} issues")
    
    # Test filter combinations
    print(f"\n🧪 TESTING FILTER COMBINATIONS:")
    
    # Test 1: CMS system filter
    cms_issues = df[df['Summary'].str.contains('CMS', case=False, na=False)]
    print(f"   CMS System Filter: {len(cms_issues)} issues found")
    
    # Test 2: Retail product filter
    retail_issues = df[df['Product'].str.contains('Retail', case=False, na=False)]
    print(f"   Retail Product Filter: {len(retail_issues)} issues found")
    
    # Test 3: DFS India region filter
    india_issues = df[df['Region'].str.contains('DFS India', case=False, na=False)]
    print(f"   DFS India Region Filter: {len(india_issues)} issues found")
    
    # Test 4: Combined filter
    combined_issues = df[
        (df['Summary'].str.contains('CMS', case=False, na=False)) &
        (df['Product'].str.contains('Retail', case=False, na=False))
    ]
    print(f"   CMS + Retail Combined Filter: {len(combined_issues)} issues found")
    
    print(f"\n✅ FILTERING TEST COMPLETE!")
    print(f"📈 SUMMARY:")
    print(f"   - Total Issues: {len(df)}")
    print(f"   - CMS Issues: {len(cms_issues)}")
    print(f"   - Retail Issues: {len(retail_issues)}")
    print(f"   - DFS India Issues: {len(india_issues)}")
    print(f"   - Combined Filter Results: {len(combined_issues)}")

if __name__ == "__main__":
    test_updated_filtering()
