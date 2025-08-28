#!/usr/bin/env python3
"""
Utility script to view and export deals monitor results
"""

import sqlite3
import json
import csv
from datetime import datetime
from config import DATABASE_PATH

def view_all_offers():
    """View all offers in a formatted table"""
    try:
        with sqlite3.connect(DATABASE_PATH) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT 
                    p.name as provider_name,
                    o.source_type,
                    o.offer_provider,
                    o.coupon_code,
                    o.offer_type,
                    o.offer_value,
                    o.detected_at,
                    o.source_url
                FROM offers o 
                JOIN providers p ON o.provider_id = p.id 
                ORDER BY o.detected_at DESC
            ''')
            
            results = cursor.fetchall()
            
            if not results:
                print("No offers found in database.")
                return
            
            print(f"\n{'='*80}")
            print(f"DEALS MONITOR RESULTS - {len(results)} offers found")
            print(f"{'='*80}")
            
            for i, row in enumerate(results, 1):
                provider, source, offer_provider, coupon, offer_type, value, detected, url = row
                print(f"\n{i}. {provider} ({source.upper()})")
                print(f"   Offer Provider: {offer_provider or 'N/A'}")
                print(f"   Coupon Code: {coupon or 'N/A'}")
                print(f"   Type: {offer_type or 'N/A'}")
                print(f"   Value: {value or 'N/A'}")
                print(f"   Detected: {detected}")
                print(f"   URL: {url}")
                print(f"   {'-'*60}")
                
    except Exception as e:
        print(f"Error viewing offers: {e}")

def export_to_csv(filename="deals_export.csv"):
    """Export offers to CSV file"""
    try:
        with sqlite3.connect(DATABASE_PATH) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT 
                    p.name as provider_name,
                    o.source_type,
                    o.offer_provider,
                    o.coupon_code,
                    o.offer_type,
                    o.offer_value,
                    o.detected_at,
                    o.source_url,
                    o.raw_text
                FROM offers o 
                JOIN providers p ON o.provider_id = p.id 
                ORDER BY o.detected_at DESC
            ''')
            
            results = cursor.fetchall()
            
            if not results:
                print("No offers to export.")
                return
            
            with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
                writer = csv.writer(csvfile)
                
                # Write header
                writer.writerow([
                    'Provider', 'Source Type', 'Offer Provider', 'Coupon Code',
                    'Offer Type', 'Value', 'Detected At', 'URL', 'Raw Text'
                ])
                
                # Write data
                for row in results:
                    writer.writerow(row)
            
            print(f"Exported {len(results)} offers to {filename}")
            
    except Exception as e:
        print(f"Error exporting to CSV: {e}")

def export_to_json(filename="deals_export.json"):
    """Export offers to JSON file"""
    try:
        with sqlite3.connect(DATABASE_PATH) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT 
                    p.name as provider_name,
                    o.source_type,
                    o.offer_provider,
                    o.coupon_code,
                    o.offer_type,
                    o.offer_value,
                    o.detected_at,
                    o.source_url,
                    o.raw_text,
                    o.screenshot_path
                FROM offers o 
                JOIN providers p ON o.provider_id = p.id 
                ORDER BY o.detected_at DESC
            ''')
            
            results = cursor.fetchall()
            
            if not results:
                print("No offers to export.")
                return
            
            offers = []
            for row in results:
                offers.append({
                    'provider': row[0],
                    'source_type': row[1],
                    'offer_provider': row[2],
                    'coupon_code': row[3],
                    'offer_type': row[4],
                    'value': row[5],
                    'detected_at': row[6],
                    'url': row[7],
                    'raw_text': row[8],
                    'screenshot_path': row[9]
                })
            
            with open(filename, 'w', encoding='utf-8') as jsonfile:
                json.dump(offers, jsonfile, indent=2, ensure_ascii=False)
            
            print(f"Exported {len(offers)} offers to {filename}")
            
    except Exception as e:
        print(f"Error exporting to JSON: {e}")

def get_statistics():
    """Get monitoring statistics"""
    try:
        with sqlite3.connect(DATABASE_PATH) as conn:
            cursor = conn.cursor()
            
            # Total offers
            cursor.execute('SELECT COUNT(*) FROM offers')
            total_offers = cursor.fetchone()[0]
            
            # Offers by source type
            cursor.execute('''
                SELECT source_type, COUNT(*) 
                FROM offers 
                GROUP BY source_type
            ''')
            by_source = dict(cursor.fetchall())
            
            # Offers by provider
            cursor.execute('''
                SELECT p.name, COUNT(*) 
                FROM offers o 
                JOIN providers p ON o.provider_id = p.id 
                GROUP BY p.name
            ''')
            by_provider = dict(cursor.fetchall())
            
            # Recent offers (last 24 hours)
            cursor.execute('''
                SELECT COUNT(*) 
                FROM offers 
                WHERE detected_at >= datetime('now', '-1 day')
            ''')
            recent_offers = cursor.fetchone()[0]
            
            print(f"\n{'='*50}")
            print("MONITORING STATISTICS")
            print(f"{'='*50}")
            print(f"Total Offers: {total_offers}")
            print(f"Recent Offers (24h): {recent_offers}")
            print(f"\nBy Source Type:")
            for source, count in by_source.items():
                print(f"  {source}: {count}")
            print(f"\nBy Provider:")
            for provider, count in by_provider.items():
                print(f"  {provider}: {count}")
            
    except Exception as e:
        print(f"Error getting statistics: {e}")

def main():
    """Main function with menu"""
    while True:
        print(f"\n{'='*40}")
        print("DEALS MONITOR - RESULTS VIEWER")
        print(f"{'='*40}")
        print("1. View all offers")
        print("2. Export to CSV")
        print("3. Export to JSON")
        print("4. Show statistics")
        print("5. Exit")
        
        choice = input("\nEnter your choice (1-5): ").strip()
        
        if choice == '1':
            view_all_offers()
        elif choice == '2':
            filename = input("Enter CSV filename (default: deals_export.csv): ").strip()
            if not filename:
                filename = "deals_export.csv"
            export_to_csv(filename)
        elif choice == '3':
            filename = input("Enter JSON filename (default: deals_export.json): ").strip()
            if not filename:
                filename = "deals_export.json"
            export_to_json(filename)
        elif choice == '4':
            get_statistics()
        elif choice == '5':
            print("Goodbye!")
            break
        else:
            print("Invalid choice. Please try again.")

if __name__ == "__main__":
    main()
