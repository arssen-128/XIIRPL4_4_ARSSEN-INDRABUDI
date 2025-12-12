#!/usr/bin/env python3
"""Smart Multi-Line Handler untuk handle input user yang menggunakan ganti baris"""

import logging
# import re  # REMOVED - NO REGEX MATCHING!
from typing import Dict, List, Tuple, Optional
from datetime import datetime

logger = logging.getLogger(__name__)

class SmartMultiLineHandler:
    """Handler canggih untuk multi-line input dengan ganti baris"""
    
    def __init__(self):
        self.max_line_length = 80  # Maksimal karakter per baris
        self.max_lines = 10        # Maksimal jumlah baris
        
    def process_multi_line_input(self, user_input: str) -> Dict:
        """Process multi-line input dan return structured data"""
        try:
            logger.info(f"Processing multi-line input: {repr(user_input)}")
            
            # Step 1: Normalize line breaks
            normalized_input = self._normalize_line_breaks(user_input)
            
            # Step 2: Split into lines
            lines = self._split_into_lines(normalized_input)
            
            # Step 3: Analyze each line
            analyzed_lines = self._analyze_lines(lines)
            
            # Step 4: Group related lines
            grouped_content = self._group_related_content(analyzed_lines)
            
            # Step 5: Generate structured output
            result = self._generate_structured_output(grouped_content, user_input)
            
            logger.info(f"Multi-line processing result: {result}")
            return result
            
        except Exception as e:
            logger.error(f"Error in multi-line processing: {e}")
            return self._get_fallback_result(user_input)
    
    def _normalize_line_breaks(self, user_input: str) -> str:
        """Normalize berbagai jenis line breaks"""
        try:
            if not user_input:
                return user_input
            
            # Normalize line breaks
            normalized = user_input.replace('\r\n', '\n')  # Windows
            normalized = normalized.replace('\r', '\n')     # Mac (old)
            
            # Hapus trailing whitespace dari setiap baris
            lines = normalized.split('\n')
            cleaned_lines = [line.rstrip() for line in lines]
            
            # Join kembali dengan \n
            result = '\n'.join(cleaned_lines)
            
            logger.info(f"Normalized line breaks: {repr(result)}")
            return result
            
        except Exception as e:
            logger.error(f"Error normalizing line breaks: {e}")
            return user_input
    
    def _split_into_lines(self, normalized_input: str) -> List[str]:
        """Split input menjadi baris-baris yang valid"""
        try:
            lines = normalized_input.split('\n')
            
            # Filter baris yang kosong atau hanya whitespace
            valid_lines = []
            for line in lines:
                line = line.strip()
                if line:  # Hanya baris yang tidak kosong
                    valid_lines.append(line)
            
            # Batasi jumlah baris
            if len(valid_lines) > self.max_lines:
                logger.warning(f"Too many lines ({len(valid_lines)}), limiting to {self.max_lines}")
                valid_lines = valid_lines[:self.max_lines]
            
            logger.info(f"Split into {len(valid_lines)} valid lines")
            return valid_lines
            
        except Exception as e:
            logger.error(f"Error splitting into lines: {e}")
            return [normalized_input]
    
    def _analyze_lines(self, lines: List[str]) -> List[Dict]:
        """Analyze setiap baris untuk intent dan content"""
        try:
            analyzed_lines = []
            
            for i, line in enumerate(lines):
                line_analysis = {
                    'line_number': i + 1,
                    'content': line,
                    'length': len(line),
                    'intent_hint': self._detect_intent_hint(line),
                    'has_location': self._detect_location_reference(line),
                    'has_weather_intent': self._detect_weather_intent(line),
                    'has_earthquake_intent': self._detect_earthquake_intent(line),
                    'is_question': self._detect_question_format(line),
                    'priority': self._calculate_line_priority(line)
                }
                
                analyzed_lines.append(line_analysis)
                logger.info(f"Line {i+1} analysis: {line_analysis}")
            
            return analyzed_lines
            
        except Exception as e:
            logger.error(f"Error analyzing lines: {e}")
            return []
    
    def _detect_intent_hint(self, line: str) -> str:
        """Detect intent hint dari baris tertentu"""
        try:
            line_lower = line.lower()
            
            # Weather-related patterns
            weather_patterns = [
                'cuaca', 'hujan', 'panas', 'dingin', 'angin', 'kelembaban',
                'suhu', 'musim', 'kemarau', 'berawan', 'cerah', 'mendung',
                'visibilitas', 'tekanan', 'udara', 'atmosfer', 'iklim'
            ]
            
            # Earthquake-related patterns
            earthquake_patterns = [
                'gempa', 'tsunami', 'bencana', 'alam', 'magnitudo', 'episentrum',
                'kedalaman', 'getaran', 'seismik', 'tektonik'
            ]
            
            # Check weather
            for pattern in weather_patterns:
                if pattern in line_lower:
                    return 'weather'
            
            # Check earthquake
            for pattern in earthquake_patterns:
                if pattern in line_lower:
                    return 'earthquake'
            
            return 'general'
            
        except Exception as e:
            logger.error(f"Error detecting intent hint: {e}")
            return 'general'
    
    def _detect_location_reference(self, line: str) -> bool:
        """Detect apakah baris mengandung referensi lokasi menggunakan AI"""
        
        try:
            # Gunakan AI untuk deteksi lokasi - NO KEYWORD MATCHING!
            logger.info(f"[Smart Multi Line] Using AI for location detection: {line}")
            
            # Delegate ke AI handler untuk deteksi yang lebih cerdas
            from core.deepseek_ai_handler import DeepSeekAIHandler
            ai_handler = DeepSeekAIHandler()
            
            # Gunakan AI untuk klasifikasi intent
            intent_result = ai_handler.stage1_intent_classification(line, "temp_user")
            
            if intent_result and intent_result.get('intent') == 'Weather':
                # Check if it contains location reference
                entities = ai_handler.stage2_weather_entity_extraction(line, "temp_user")
                if entities and entities.get('lokasi') and entities.get('lokasi') != 'konteks_user':
                    logger.info(f"[Smart Multi Line] AI detected location reference")
                    return True
            
            logger.info(f"[Smart Multi Line] AI did not detect location reference")
            return False
            
        except Exception as e:
            logger.error(f"Error detecting location reference: {e}")
            return False
    
    def _detect_weather_intent(self, line: str) -> bool:
        """Detect apakah baris mengandung intent cuaca menggunakan AI"""
        try:
            # Gunakan AI untuk deteksi cuaca - NO KEYWORD MATCHING!
            logger.info(f"[Smart Multi Line] Using AI for weather intent detection: {line}")
            
            # Delegate ke AI handler untuk deteksi yang lebih cerdas
            from core.deepseek_ai_handler import DeepSeekAIHandler
            ai_handler = DeepSeekAIHandler()
            
            # Gunakan AI untuk klasifikasi intent
            intent_result = ai_handler.stage1_intent_classification(line, "temp_user")
            
            if intent_result and intent_result.get('intent') == 'Weather':
                logger.info(f"[Smart Multi Line] AI detected weather intent")
                return True
            
            logger.info(f"[Smart Multi Line] AI did not detect weather intent")
            return False
            
        except Exception as e:
            logger.error(f"Error detecting weather intent: {e}")
            return False
    
    def _detect_earthquake_intent(self, line: str) -> bool:
        """Detect apakah baris mengandung intent gempa menggunakan AI"""
        try:
            # Gunakan AI untuk deteksi gempa - NO KEYWORD MATCHING!
            logger.info(f"[Smart Multi Line] Using AI for earthquake intent detection: {line}")
            
            # Delegate ke AI handler untuk deteksi yang lebih cerdas
            from core.deepseek_ai_handler import DeepSeekAIHandler
            ai_handler = DeepSeekAIHandler()
            
            # Gunakan AI untuk klasifikasi intent
            intent_result = ai_handler.stage1_intent_classification(line, "temp_user")
            
            if intent_result and intent_result.get('intent') == 'Earthquake':
                logger.info(f"[Smart Multi Line] AI detected earthquake intent")
                return True
            
            logger.info(f"[Smart Multi Line] AI did not detect earthquake intent")
            return False
            
        except Exception as e:
            logger.error(f"Error detecting earthquake intent: {e}")
            return False
    
    def _detect_question_format(self, line: str) -> bool:
        """Detect apakah baris berbentuk pertanyaan"""
        try:
            question_indicators = ['?', 'apa', 'bagaimana', 'kapan', 'dimana', 'siapa', 'kenapa']
            
            line_lower = line.lower()
            return any(indicator in line_lower for indicator in question_indicators)
            
        except Exception as e:
            logger.error(f"Error detecting question format: {e}")
            return False
    
    def _calculate_line_priority(self, line: str) -> int:
        """Calculate priority untuk baris tertentu"""
        try:
            priority = 0
            
            # Priority berdasarkan intent
            if self._detect_weather_intent(line):
                priority += 10
            if self._detect_earthquake_intent(line):
                priority += 10
            
            # Priority berdasarkan lokasi
            if self._detect_location_reference(line):
                priority += 5
            
            # Priority berdasarkan format pertanyaan
            if self._detect_question_format(line):
                priority += 3
            
            # Priority berdasarkan panjang (baris yang lebih pendek = lebih fokus)
            if len(line) < 50:
                priority += 2
            
            return priority
            
        except Exception as e:
            logger.error(f"Error calculating line priority: {e}")
            return 0
    
    def _group_related_content(self, analyzed_lines: List[Dict]) -> Dict:
        """Group content berdasarkan intent dan konteks"""
        try:
            # Sort berdasarkan priority
            sorted_lines = sorted(analyzed_lines, key=lambda x: x['priority'], reverse=True)
            
            # Group berdasarkan intent
            weather_lines = [line for line in sorted_lines if line['intent_hint'] == 'weather']
            earthquake_lines = [line for line in sorted_lines if line['intent_hint'] == 'earthquake']
            general_lines = [line for line in sorted_lines if line['intent_hint'] == 'general']
            
            # Ambil baris dengan priority tertinggi sebagai primary
            primary_line = sorted_lines[0] if sorted_lines else None
            
            # Group related content
            grouped = {
                'primary_intent': primary_line['intent_hint'] if primary_line else 'general',
                'primary_line': primary_line,
                'weather_content': weather_lines,
                'earthquake_content': earthquake_lines,
                'general_content': general_lines,
                'all_lines': sorted_lines,
                'total_lines': len(sorted_lines),
                'has_mixed_intent': len(set(line['intent_hint'] for line in sorted_lines)) > 1
            }
            
            logger.info(f"Grouped content: {grouped}")
            return grouped
            
        except Exception as e:
            logger.error(f"Error grouping content: {e}")
            return {'primary_intent': 'general', 'all_lines': analyzed_lines}
    
    def _generate_structured_output(self, grouped_content: Dict, original_input: str) -> Dict:
        """Generate structured output untuk multi-line input"""
        try:
            primary_intent = grouped_content.get('primary_intent', 'general')
            primary_line = grouped_content.get('primary_line', {})
            
            # Generate combined message untuk AI processing
            if grouped_content.get('has_mixed_intent', False):
                # Jika ada mixed intent, gabungkan dengan separator yang jelas
                combined_message = self._combine_mixed_intent_lines(grouped_content)
            else:
                # Jika single intent, gunakan primary line
                combined_message = primary_line.get('content', original_input)
            
            # Generate context information
            context_info = self._generate_context_info(grouped_content)
            
            result = {
                'success': True,
                'original_input': original_input,
                'processed_input': combined_message,
                'primary_intent': primary_intent,
                'line_count': grouped_content.get('total_lines', 1),
                'has_multi_line': grouped_content.get('total_lines', 1) > 1,
                'context_info': context_info,
                'structured_lines': grouped_content.get('all_lines', []),
                'recommended_processing': self._get_processing_recommendation(grouped_content),
                'timestamp': datetime.now().isoformat()
            }
            
            return result
            
        except Exception as e:
            logger.error(f"Error generating structured output: {e}")
            return self._get_fallback_result(original_input)
    
    def _combine_mixed_intent_lines(self, grouped_content: Dict) -> str:
        """Combine lines dengan mixed intent"""
        try:
            lines = grouped_content.get('all_lines', [])
            
            # Ambil 2-3 baris dengan priority tertinggi
            top_lines = lines[:3]
            
            # Combine dengan separator yang jelas
            combined = ' | '.join([line['content'] for line in top_lines])
            
            # Tambahkan konteks
            if len(lines) > 3:
                combined += f" | [Total {len(lines)} baris input]"
            
            return combined
            
        except Exception as e:
            logger.error(f"Error combining mixed intent lines: {e}")
            return grouped_content.get('primary_line', {}).get('content', '')
    
    def _generate_context_info(self, grouped_content: Dict) -> Dict:
        """Generate context information untuk AI processing"""
        try:
            context = {
                'multi_line_detected': grouped_content.get('total_lines', 1) > 1,
                'intent_distribution': {},
                'location_references': 0,
                'question_count': 0,
                'average_line_length': 0
            }
            
            lines = grouped_content.get('all_lines', [])
            
            if lines:
                # Intent distribution
                intent_counts = {}
                location_count = 0
                question_count = 0
                total_length = 0
                
                for line in lines:
                    intent = line.get('intent_hint', 'general')
                    intent_counts[intent] = intent_counts.get(intent, 0) + 1
                    
                    if line.get('has_location', False):
                        location_count += 1
                    
                    if line.get('is_question', False):
                        question_count += 1
                    
                    total_length += line.get('length', 0)
                
                context['intent_distribution'] = intent_counts
                context['location_references'] = location_count
                context['question_count'] = question_count
                context['average_line_length'] = total_length / len(lines) if lines else 0
            
            return context
            
        except Exception as e:
            logger.error(f"Error generating context info: {e}")
            return {}
    
    def _get_processing_recommendation(self, grouped_content: Dict) -> str:
        """Get recommendation untuk processing multi-line input"""
        try:
            total_lines = grouped_content.get('total_lines', 1)
            has_mixed_intent = grouped_content.get('has_mixed_intent', False)
            
            if total_lines == 1:
                return "single_line_processing"
            elif has_mixed_intent:
                return "mixed_intent_processing"
            else:
                return "multi_line_single_intent"
                
        except Exception as e:
            logger.error(f"Error getting processing recommendation: {e}")
            return "single_line_processing"
    
    def _get_fallback_result(self, original_input: str) -> Dict:
        """Get fallback result jika processing gagal"""
        return {
            'success': False,
            'original_input': original_input,
            'processed_input': original_input,
            'primary_intent': 'general',
            'line_count': 1,
            'has_multi_line': False,
            'context_info': {},
            'structured_lines': [],
            'recommended_processing': 'single_line_processing',
            'error': 'Multi-line processing failed, using fallback',
            'timestamp': datetime.now().isoformat()
        }
    
    def format_input_for_display(self, user_input: str) -> str:
        """Format input untuk display yang rapi"""
        try:
            if not user_input:
                return user_input
            
            # Normalize line breaks
            normalized = self._normalize_line_breaks(user_input)
            
            # Split dan format setiap baris
            lines = normalized.split('\n')
            formatted_lines = []
            
            for line in lines:
                line = line.strip()
                if line:
                    # Wrap long lines
                    if len(line) > self.max_line_length:
                        wrapped_lines = self._wrap_long_line(line)
                        formatted_lines.extend(wrapped_lines)
                    else:
                        formatted_lines.append(line)
            
            # Join dengan line breaks yang rapi
            result = '\n'.join(formatted_lines)
            
            return result
            
        except Exception as e:
            logger.error(f"Error formatting input for display: {e}")
            return user_input
    
    def _wrap_long_line(self, long_line: str) -> List[str]:
        """Wrap long line menjadi multiple lines"""
        try:
            if len(long_line) <= self.max_line_length:
                return [long_line]
            
            wrapped_lines = []
            current_line = ""
            
            words = long_line.split()
            
            for word in words:
                # Check if adding this word would exceed max length
                if len(current_line + " " + word) <= self.max_line_length:
                    if current_line:
                        current_line += " " + word
                    else:
                        current_line = word
                else:
                    # Current line is full, start new line
                    if current_line:
                        wrapped_lines.append(current_line)
                    current_line = word
            
            # Add the last line
            if current_line:
                wrapped_lines.append(current_line)
            
            return wrapped_lines
            
        except Exception as e:
            logger.error(f"Error wrapping long line: {e}")
            return [long_line]
