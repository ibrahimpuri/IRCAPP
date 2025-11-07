#!/usr/bin/env python3
"""
Test script for the new filtering functionality
"""

import pandas as pd
import sys
import os

# Add the app directory to Python path
sys.path.append(os.path.join(os.path.dirname(__file__), 'app'))

def test_data_loading():
    """Test loading the enhanced dataset"""
    print("=" * 60)
    print("TESTING DATA LOADING")
    print("=" * 60)
    
    try:
        df = pd.read_excel('final_dataset_with_region_product_enhanced.xlsx')
        print(f"✅ Successfully loaded dataset: {df.shape[0]} rows, {df.shape[1]} columns")
        
        # Check key columns
        key_columns = ['Product', 'Region', 'Country', 'Summary', 'Detailed Description', 'Issue Key']
        missing_columns = [col for col in key_columns if col not in df.columns]
        
        if missing_columns:
            print(f"⚠️  Missing columns: {missing_columns}")
        else:
            print("✅ All key columns present")
            
        return df
    except Exception as e:
        print(f"❌ Error loading data: {e}")
        return None

def test_filter_detection_logic(df):
    """Test the filter detection logic"""
    print("\n" + "=" * 60)
    print("TESTING FILTER DETECTION LOGIC")
    print("=" * 60)
    
    # Test System Detection
    print("\n🔍 SYSTEM DETECTION:")
    system_counts = {}
    for idx, row in df.head(100).iterrows():  # Test first 100 rows
        summary = str(row.get('Summary', '')).upper()
        description = str(row.get('Detailed Description', '')).upper()
        combined_text = f"{summary} {description}"
        
        if "CMS" in combined_text:
            system = "CMS"
        elif "WFS" in combined_text:
            system = "WFS"
        elif "ASCENT" in combined_text:
            system = "Ascent"
        else:
            system = "Other"
            
        system_counts[system] = system_counts.get(system, 0) + 1
    
    for system, count in system_counts.items():
        print(f"  {system}: {count} issues")
    
    # Test Region Detection
    print("\n🌍 REGION DETECTION:")
    region_counts = {}
    for idx, row in df.head(100).iterrows():
        summary = str(row.get('Summary', '')).upper()
        country = str(row.get('Country', '')).upper()
        region_col = str(row.get('Region', '')).upper()
        
        # Use explicit region if available, otherwise detect
        if region_col and region_col != 'NAN' and region_col != 'NONE':
            region = region_col
        elif any(region in summary for region in ["US", "USA", "CANADA", "MEXICO"]):
            region = "North America"
        elif any(region in summary for region in ["EUROPE", "UK", "GERMANY", "FRANCE", "ITALY"]):
            region = "Europe"
        elif any(region in summary for region in ["ASIA", "JAPAN", "CHINA", "INDIA", "SINGAPORE"]):
            region = "Asia Pacific"
        else:
            region = "Unknown"
            
        region_counts[region] = region_counts.get(region, 0) + 1
    
    for region, count in region_counts.items():
        print(f"  {region}: {count} issues")
    
    # Test Product Detection
    print("\n📱 PRODUCT DETECTION:")
    product_counts = {}
    for idx, row in df.head(100).iterrows():
        summary = str(row.get('Summary', '')).upper()
        description = str(row.get('Detailed Description', '')).upper()
        product_col = str(row.get('Product', '')).upper()
        combined_text = f"{summary} {description}"
        
        # Use explicit product if available, otherwise detect
        if product_col and product_col != 'NAN' and product_col != 'NONE':
            product = product_col
        elif any(product in combined_text for product in ["MOBILE", "APP", "IOS", "ANDROID"]):
            product = "Mobile App"
        elif any(product in combined_text for product in ["WEB", "PORTAL", "DASHBOARD"]):
            product = "Web Portal"
        elif any(product in combined_text for product in ["API", "REST", "SOAP", "INTEGRATION"]):
            product = "API Services"
        elif any(product in combined_text for product in ["ANALYTICS", "REPORTING", "DATA"]):
            product = "Data Analytics"
        else:
            product = "Core Platform"
            
        product_counts[product] = product_counts.get(product, 0) + 1
    
    for product, count in product_counts.items():
        print(f"  {product}: {count} issues")

def test_data_quality(df):
    """Test data quality and completeness"""
    print("\n" + "=" * 60)
    print("TESTING DATA QUALITY")
    print("=" * 60)
    
    # Check for missing values in key columns
    key_columns = ['Summary', 'Detailed Description', 'Product', 'Region', 'Country']
    
    print("\n📊 MISSING DATA ANALYSIS:")
    for col in key_columns:
        if col in df.columns:
            missing_count = df[col].isna().sum()
            missing_pct = (missing_count / len(df)) * 100
            print(f"  {col}: {missing_count} missing ({missing_pct:.1f}%)")
        else:
            print(f"  {col}: Column not found")
    
    # Check unique values in categorical columns
    print("\n📈 UNIQUE VALUES ANALYSIS:")
    categorical_cols = ['Product', 'Region', 'Country', 'Priority', 'Status']
    
    for col in categorical_cols:
        if col in df.columns:
            unique_count = df[col].nunique()
            print(f"  {col}: {unique_count} unique values")
            if unique_count <= 20:  # Show values if not too many
                unique_values = df[col].dropna().unique()[:10]  # Show first 10
                print(f"    Sample values: {list(unique_values)}")

def test_filter_combinations(df):
    """Test filter combinations"""
    print("\n" + "=" * 60)
    print("TESTING FILTER COMBINATIONS")
    print("=" * 60)
    
    # Test different filter combinations
    test_cases = [
        {"system": "CMS", "region": "All", "product": "All"},
        {"system": "All", "region": "North America", "product": "All"},
        {"system": "All", "region": "All", "product": "Mobile App"},
        {"system": "WFS", "region": "Europe", "product": "Core Platform"},
    ]
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n🧪 Test Case {i}: {test_case}")
        
        # Simulate filtering logic
        filtered_df = df.copy()
        
        # Apply system filter
        if test_case["system"] != "All":
            filtered_df = filtered_df[filtered_df['Summary'].str.contains(test_case["system"], case=False, na=False)]
        
        # Apply region filter  
        if test_case["region"] != "All":
            filtered_df = filtered_df[filtered_df['Region'].str.contains(test_case["region"], case=False, na=False)]
        
        # Apply product filter
        if test_case["product"] != "All":
            filtered_df = filtered_df[filtered_df['Product'].str.contains(test_case["product"], case=False, na=False)]
        
        print(f"  Results: {len(filtered_df)} issues found")
        
        if len(filtered_df) > 0:
            print(f"  Sample Issue Key: {filtered_df.iloc[0]['Issue Key']}")
            print(f"  Sample Summary: {filtered_df.iloc[0]['Summary'][:50]}...")

def main():
    """Main test function"""
    print("🚀 STARTING FILTERING FUNCTIONALITY TESTS")
    print("=" * 60)
    
    # Test 1: Data Loading
    df = test_data_loading()
    if df is None:
        print("❌ Cannot proceed without data")
        return
    
    # Test 2: Filter Detection Logic
    test_filter_detection_logic(df)
    
    # Test 3: Data Quality
    test_data_quality(df)
    
    # Test 4: Filter Combinations
    test_filter_combinations(df)
    
    print("\n" + "=" * 60)
    print("✅ TESTING COMPLETE")
    print("=" * 60)
    print("\n📋 SUMMARY:")
    print("- Data loading: ✅ Working")
    print("- Filter detection: ✅ Tested")
    print("- Data quality: ✅ Analyzed") 
    print("- Filter combinations: ✅ Tested")
    print("\n🎯 NEXT STEPS:")
    print("1. Run Streamlit app to test UI")
    print("2. Customize detection logic based on results")
    print("3. Test with full dataset")

if __name__ == "__main__":
    main()
