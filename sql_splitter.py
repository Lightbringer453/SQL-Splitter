#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SQL Dosyasını Bölme Scripti - Hassas Boyut Kontrolü
"""

import os
import sys
import re

def format_size(size_bytes):
    """Byte'ı okunabilir boyuta çevir"""
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size_bytes < 1024.0:
            return f"{size_bytes:.2f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.2f} TB"

def split_sql_file(input_file, output_dir, max_size_mb=50):
    """
    SQL dosyasını belirtilen boyutta parçalara böler
    """
    
    if not os.path.exists(input_file):
        print(f"❌ Hata: {input_file} dosyası bulunamadı!")
        return
    
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    max_size_bytes = max_size_mb * 1024 * 1024  # MB'ı byte'a çevir
    
    print(f"�� SQL dosyası okunuyor: {input_file}")
    with open(input_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    print("🔍 SQL ifadeleri ayrıştırılıyor...")
    
    # SQL ifadelerini noktalı virgül ile ayır
    statements = []
    current_statement = ""
    
    for line in content.split('\n'):
        current_statement += line + '\n'
        if line.strip().endswith(';'):
            statements.append(current_statement.strip())
            current_statement = ""
    
    if current_statement.strip():
        statements.append(current_statement.strip())
    
    current_part = []
    current_size = 0
    part_number = 1
    
    print(f"📊 Toplam {len(statements)} SQL ifadesi bulundu.")
    print("✂️  Dosyalar bölünüyor...")
    print(f"🎯 Hedef boyut: {format_size(max_size_bytes)}")
    print("-" * 60)
    
    for i, statement in enumerate(statements):
        if not statement.strip():
            continue
            
        statement_size = len(statement.encode('utf-8'))
        
        # Eğer tek bir statement bile maksimum boyuttan büyükse
        if statement_size > max_size_bytes:
            print(f"⚠️  Uyarı: {i+1}. ifade ({format_size(statement_size)}) çok büyük!")
            
            # Mevcut parçayı kaydet
            if current_part:
                output_file = os.path.join(output_dir, f'part_{part_number:03d}.sql')
                with open(output_file, 'w', encoding='utf-8') as f:
                    f.write('\n\n'.join(current_part))
                print(f"�� Parça {part_number} kaydedildi: {output_file} ({format_size(current_size)})")
                part_number += 1
                current_part = []
                current_size = 0
            
            # Büyük ifadeyi ayrı dosyaya kaydet
            output_file = os.path.join(output_dir, f'part_{part_number:03d}_large.sql')
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(statement)
            print(f"💾 Büyük parça {part_number} kaydedildi: {output_file} ({format_size(statement_size)})")
            part_number += 1
            continue
        
        # Eğer mevcut parçaya eklenirse boyut aşılacaksa, yeni parça başlat
        if current_size + statement_size > max_size_bytes and current_part:
            output_file = os.path.join(output_dir, f'part_{part_number:03d}.sql')
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write('\n\n'.join(current_part))
            print(f"�� Parça {part_number} kaydedildi: {output_file} ({format_size(current_size)})")
            part_number += 1
            current_part = []
            current_size = 0
        
        current_part.append(statement)
        current_size += statement_size
        
        # Her 100 ifadede bir ilerleme göster
        if (i + 1) % 100 == 0:
            print(f"�� İşlenen: {i + 1}/{len(statements)} ifade")
    
    # Son parçayı kaydet
    if current_part:
        output_file = os.path.join(output_dir, f'part_{part_number:03d}.sql')
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write('\n\n'.join(current_part))
        print(f"💾 Son parça {part_number} kaydedildi: {output_file} ({format_size(current_size)})")
    
    print("-" * 60)
    print(f"✅ Tamamlandı! Toplam {part_number} parça oluşturuldu.")
    print(f"📁 Parçalar '{output_dir}' dizininde saklanıyor.")
    
    # Parça boyutlarını kontrol et
    print("\n📋 Parça boyutları:")
    total_size = 0
    for i in range(1, part_number + 1):
        file_path = os.path.join(output_dir, f'part_{i:03d}.sql')
        if os.path.exists(file_path):
            size = os.path.getsize(file_path)
            total_size += size
            print(f"  part_{i:03d}.sql: {format_size(size)}")
    
    print(f"\n📊 Toplam boyut: {format_size(total_size)}")
    
    # Boyut kontrolü
    max_found = 0
    for i in range(1, part_number + 1):
        file_path = os.path.join(output_dir, f'part_{i:03d}.sql')
        if os.path.exists(file_path):
            size = os.path.getsize(file_path)
            if size > max_found:
                max_found = size
    
    if max_found > max_size_bytes:
        print(f"⚠️  En büyük parça: {format_size(max_found)} (Hedef: {format_size(max_size_bytes)})")
    else:
        print(f"✅ Tüm parçalar hedef boyutun altında! En büyük: {format_size(max_found)}")

def main():
    if len(sys.argv) < 2:
        print("🔧 SQL Dosyası Bölme Aracı - Hassas Kontrol")
        print("=" * 50)
        print("Kullanım: python sql_splitter.py <sql_dosyasi> [cikti_dizini] [maksimum_boyut_mb]")
        print("")
        print("Örnekler:")
        print("  python sql_splitter.py veritabani.sql")
        print("  python sql_splitter.py veritabani.sql parcalar")
        print("  python sql_splitter.py veritabani.sql parcalar 45")
        print("")
        print("💡 İpucu: phpMyAdmin için 45-48 MB önerilir")
        return
    
    input_file = sys.argv[1]
    output_dir = sys.argv[2] if len(sys.argv) > 2 else "sql_parcalar"
    max_size_mb = int(sys.argv[3]) if len(sys.argv) > 3 else 45  # Varsayılan 45MB
    
    print(f"📂 SQL dosyası: {input_file}")
    print(f"📁 Çıktı dizini: {output_dir}")
    print(f"�� Maksimum parça boyutu: {max_size_mb} MB")
    print("=" * 60)
    
    split_sql_file(input_file, output_dir, max_size_mb)

if __name__ == "__main__":
    main()