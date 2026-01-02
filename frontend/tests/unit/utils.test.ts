/**
 * Unit Tests for Utility Functions.
 *
 * Tests the utility functions in src/lib/utils.ts
 * including formatting, class name merging, and color helpers.
 *
 * Author: Ecuador Data Guard Team
 * Version: 1.0.0
 */

import {
  cn,
  formatDate,
  formatCurrency,
  formatPercentage,
  getRiskColor,
  getRiskBadgeColor,
} from '@/lib/utils';

describe('Utility Functions', () => {
  // -----------------------------------------------------------------------------
  // cn (class name merger) Tests
  // -----------------------------------------------------------------------------
  describe('cn()', () => {
    it('should merge class names correctly', () => {
      const result = cn('base-class', 'secondary-class');
      expect(result).toBe('base-class secondary-class');
    });

    it('should handle conditional classes', () => {
      const isActive = true;
      const isDisabled = false;

      const result = cn('base-class', isActive && 'active-class', isDisabled && 'disabled-class');

      expect(result).toContain('base-class');
      expect(result).toContain('active-class');
      expect(result).not.toContain('disabled-class');
    });

    it('should handle Tailwind CSS classes with same base', () => {
      const result = cn('p-2 p-4');
      // twMerge should keep the last p-4
      expect(result).toBe('p-4');
    });

    it('should handle empty inputs', () => {
      const result = cn();
      expect(result).toBe('');
    });

    it('should handle undefined and null inputs', () => {
      const result = cn('class1', undefined, null, 'class2');
      expect(result).toBe('class1 class2');
    });

    it('should handle array inputs', () => {
      const result = cn(['class1', 'class2'], 'class3');
      expect(result).toContain('class1');
      expect(result).toContain('class2');
      expect(result).toContain('class3');
    });
  });

  // -----------------------------------------------------------------------------
  // formatDate Tests
  // -----------------------------------------------------------------------------
  describe('formatDate()', () => {
    it('should format date string correctly', () => {
      const date = '2025-01-15';
      const result = formatDate(date);

      expect(result).toContain('2025');
      expect(result).toContain('enero');
      expect(result).toContain('15');
    });

    it('should format Date object correctly', () => {
      const date = new Date('2025-06-20');
      const result = formatDate(date);

      expect(result).toContain('2025');
      expect(result).toContain('junio');
      expect(result).toContain('20');
    });

    it('should handle ISO date format', () => {
      const date = '2025-12-31T23:59:59Z';
      const result = formatDate(date);

      expect(result).toContain('2025');
      expect(result).toContain('diciembre');
    });

    it('should handle invalid date gracefully', () => {
      const date = 'invalid-date';
      const result = formatDate(date);

      // Should return Invalid Date string
      expect(result).toContain('Invalid');
    });
  });

  // -----------------------------------------------------------------------------
  // formatCurrency Tests
  // -----------------------------------------------------------------------------
  describe('formatCurrency()', () => {
    it('should format positive number as USD currency', () => {
      const result = formatCurrency(1500);

      expect(result).toContain('1');
      expect(result).toContain('500');
      expect(result).toContain('$');
    });

    it('should format zero correctly', () => {
      const result = formatCurrency(0);

      expect(result).toContain('0');
      expect(result).toContain('$');
    });

    it('should format negative number', () => {
      const result = formatCurrency(-500);

      expect(result).toContain('-');
      expect(result).toContain('500');
    });

    it('should format decimal numbers', () => {
      const result = formatCurrency(1234.56);

      expect(result).toContain('1');
      expect(result).toContain('234');
      expect(result).toContain('56');
    });

    it('should handle large numbers', () => {
      const result = formatCurrency(1000000);

      expect(result).toContain('1');
      expect(result).toContain('000');
      expect(result).toContain('$');
    });
  });

  // -----------------------------------------------------------------------------
  // formatPercentage Tests
  // -----------------------------------------------------------------------------
  describe('formatPercentage()', () => {
    it('should convert decimal to percentage with one decimal', () => {
      const result = formatPercentage(0.75);

      expect(result).toBe('75.0%');
    });

    it('should handle zero', () => {
      const result = formatPercentage(0);

      expect(result).toBe('0.0%');
    });

    it('should handle one (100%)', () => {
      const result = formatPercentage(1);

      expect(result).toBe('100.0%');
    });

    it('should handle small decimals', () => {
      const result = formatPercentage(0.05);

      expect(result).toBe('5.0%');
    });

    it('should handle values greater than 1', () => {
      const result = formatPercentage(1.5);

      expect(result).toBe('150.0%');
    });

    it('should handle negative values', () => {
      const result = formatPercentage(-0.25);

      expect(result).toBe('-25.0%');
    });
  });

  // -----------------------------------------------------------------------------
  // getRiskColor Tests
  // -----------------------------------------------------------------------------
  describe('getRiskColor()', () => {
    it('should return correct color for excellent', () => {
      const result = getRiskColor('excellent');

      expect(result).toBe('text-green-600 bg-green-100');
    });

    it('should return correct color for good', () => {
      const result = getRiskColor('good');

      expect(result).toBe('text-blue-600 bg-blue-100');
    });

    it('should return correct color for fair', () => {
      const result = getRiskColor('fair');

      expect(result).toBe('text-yellow-600 bg-yellow-100');
    });

    it('should return correct color for poor', () => {
      const result = getRiskColor('poor');

      expect(result).toBe('text-orange-600 bg-orange-100');
    });

    it('should return correct color for critical', () => {
      const result = getRiskColor('critical');

      expect(result).toBe('text-red-600 bg-red-100');
    });

    it('should return default color for unknown level', () => {
      const result = getRiskColor('unknown');

      expect(result).toBe('text-gray-600 bg-gray-100');
    });

    it('should return default color for empty string', () => {
      const result = getRiskColor('');

      expect(result).toBe('text-gray-600 bg-gray-100');
    });

    it('should handle case insensitive input', () => {
      const result = getRiskColor('EXCELLENT');

      expect(result).toBe('text-gray-600 bg-gray-100'); // Case sensitive, so returns default
    });
  });

  // -----------------------------------------------------------------------------
  // getRiskBadgeColor Tests
  // -----------------------------------------------------------------------------
  describe('getRiskBadgeColor()', () => {
    it('should return correct color for CRITICO', () => {
      const result = getRiskBadgeColor('CRITICO');

      expect(result).toBe('bg-red-100 text-red-800 border-red-200');
    });

    it('should return correct color for ALTO', () => {
      const result = getRiskBadgeColor('ALTO');

      expect(result).toBe('bg-orange-100 text-orange-800 border-orange-200');
    });

    it('should return correct color for MEDIO', () => {
      const result = getRiskBadgeColor('MEDIO');

      expect(result).toBe('bg-yellow-100 text-yellow-800 border-yellow-200');
    });

    it('should return correct color for BAJO', () => {
      const result = getRiskBadgeColor('BAJO');

      expect(result).toBe('bg-blue-100 text-blue-800 border-blue-200');
    });

    it('should return correct color for MINIMO', () => {
      const result = getRiskBadgeColor('MINIMO');

      expect(result).toBe('bg-green-100 text-green-800 border-green-200');
    });

    it('should return default color for unknown level', () => {
      const result = getRiskBadgeColor('UNKNOWN');

      expect(result).toBe('bg-gray-100 text-gray-800 border-gray-200');
    });

    it('should return default color for empty string', () => {
      const result = getRiskBadgeColor('');

      expect(result).toBe('bg-gray-100 text-gray-800 border-gray-200');
    });

    it('should handle lowercase input (returns default)', () => {
      const result = getRiskBadgeColor('critico');

      expect(result).toBe('bg-gray-100 text-gray-800 border-gray-200');
    });
  });
});
