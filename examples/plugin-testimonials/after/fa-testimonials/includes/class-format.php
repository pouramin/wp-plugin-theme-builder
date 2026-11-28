<?php
/**
 * Display helpers: Persian digits, Jalali dates, rating stars.
 *
 * @package Fatm
 */

namespace Fatm;

defined( 'ABSPATH' ) || exit;

/**
 * Stateless formatting helpers. Storage stays Gregorian + Latin digits; only output changes.
 */
class Format {

	/**
	 * Latin digits -> Persian digits (display only).
	 *
	 * @param string|int $value Text that may contain 0-9.
	 * @return string
	 */
	public static function to_fa_digits( $value ) {
		return strtr(
			(string) $value,
			array(
				'0' => '۰',
				'1' => '۱',
				'2' => '۲',
				'3' => '۳',
				'4' => '۴',
				'5' => '۵',
				'6' => '۶',
				'7' => '۷',
				'8' => '۸',
				'9' => '۹',
			)
		);
	}

	/**
	 * Persian/Arabic-Indic digits -> Latin digits. Use before absint()/floatval() on user input.
	 *
	 * @param string|int $value Raw input.
	 * @return string
	 */
	public static function to_latin_digits( $value ) {
		return strtr(
			(string) $value,
			array(
				'۰' => '0',
				'۱' => '1',
				'۲' => '2',
				'۳' => '3',
				'۴' => '4',
				'۵' => '5',
				'۶' => '6',
				'۷' => '7',
				'۸' => '8',
				'۹' => '9',
				'٠' => '0',
				'١' => '1',
				'٢' => '2',
				'٣' => '3',
				'٤' => '4',
				'٥' => '5',
				'٦' => '6',
				'٧' => '7',
				'٨' => '8',
				'٩' => '9',
			)
		);
	}

	/**
	 * Format a timestamp for display.
	 *
	 * Jalali needs PHP's intl extension; without it the Gregorian site format is used.
	 *
	 * @param int   $timestamp Unix timestamp (UTC).
	 * @param array $options   Plugin options (jalali, fa_digits).
	 * @return string
	 */
	public static function date( $timestamp, array $options ) {
		$timestamp = (int) $timestamp;
		$persian   = ! empty( $options['fa_digits'] );

		if ( ! empty( $options['jalali'] ) && class_exists( '\IntlDateFormatter' ) ) {
			try {
				$locale = 'fa_IR@calendar=persian' . ( $persian ? '' : ';numbers=latn' );
				$fmt    = new \IntlDateFormatter(
					$locale,
					\IntlDateFormatter::NONE,
					\IntlDateFormatter::NONE,
					self::icu_timezone(),
					\IntlDateFormatter::TRADITIONAL,
					'd MMMM y'
				);
				$out    = $fmt ? $fmt->format( $timestamp ) : false;
				if ( false !== $out ) {
					return $out;
				}
			} catch ( \Throwable $e ) {
				// Fall through to Gregorian: a date must never take the page down.
				unset( $e );
			}
		}

		$out = wp_date( get_option( 'date_format' ), $timestamp );
		return $persian ? self::to_fa_digits( $out ) : $out;
	}

	/**
	 * Timezone in a form ICU accepts. wp_timezone_string() returns an offset such as
	 * "+00:00" on sites that never picked a city, and IntlDateFormatter throws on that.
	 *
	 * @return string
	 */
	private static function icu_timezone() {
		$tz = wp_timezone_string();
		return preg_match( '/^[+-]\d{2}:\d{2}$/', $tz ) ? 'GMT' . $tz : $tz;
	}

	/**
	 * A number in the visitor-chosen digit style.
	 *
	 * @param int|string $number  Number to show.
	 * @param array      $options Plugin options.
	 * @return string
	 */
	public static function number( $number, array $options ) {
		$out = number_format_i18n( (float) $number );
		return ! empty( $options['fa_digits'] ) ? self::to_fa_digits( $out ) : $out;
	}

	/**
	 * Star string such as ★★★☆☆ for a 1-5 rating.
	 *
	 * @param int $rating Rating 1-5.
	 * @return string
	 */
	public static function stars( $rating ) {
		$rating = max( 0, min( 5, (int) $rating ) );
		return str_repeat( '★', $rating ) . str_repeat( '☆', 5 - $rating );
	}
}
