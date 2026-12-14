package dev.nikonsnap.ui.theme

import androidx.compose.material3.LocalTextStyle
import androidx.compose.material3.Typography
import androidx.compose.runtime.Composable
import androidx.compose.runtime.Immutable
import androidx.compose.runtime.remember
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.AnnotatedString
import androidx.compose.ui.text.ExperimentalTextApi
import androidx.compose.ui.text.SpanStyle
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.buildAnnotatedString
import androidx.compose.ui.text.font.Font
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontVariation
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.TextUnit
import androidx.compose.ui.unit.sp
import dev.nikonsnap.R

/**
 * Open-source Jura geometric typeface (SIL OFL 1.1) reserved for the
 * brand wordmark, hero camera model titles, page titles, and section headings.
 */
@OptIn(ExperimentalTextApi::class)
val JuraFontFamily = FontFamily(
    Font(
        resId = R.font.jura_wght,
        weight = FontWeight.Normal,
        variationSettings = FontVariation.Settings(FontVariation.weight(400)),
    ),
    Font(
        resId = R.font.jura_wght,
        weight = FontWeight.Medium,
        variationSettings = FontVariation.Settings(FontVariation.weight(500)),
    ),
    Font(
        resId = R.font.jura_wght,
        weight = FontWeight.SemiBold,
        variationSettings = FontVariation.Settings(FontVariation.weight(600)),
    ),
    Font(
        resId = R.font.jura_wght,
        weight = FontWeight.Bold,
        variationSettings = FontVariation.Settings(FontVariation.weight(700)),
    ),
)

/**
 * Open-source Barlow Semi Condensed typeface (SIL OFL 1.1) for all
 * telemetry figures, hardware stamps, badges, labels, and body copy; paired
 * with SystemSans CJK fallback.
 */
val BarlowScFontFamily = FontFamily(
    Font(R.font.barlow_sc_regular, FontWeight.Normal),
    Font(R.font.barlow_sc_medium, FontWeight.Medium),
    Font(R.font.barlow_sc_semibold, FontWeight.SemiBold),
    Font(R.font.barlow_sc_bold, FontWeight.Bold),
)

val SystemSansFontFamily = FontFamily.SansSerif

@Immutable
data class NikonsnapTypeTokens(
    val displayHero: TextStyle,
    val wordmark: TextStyle,
    val telemetryHero: TextStyle,
    val telemetryLarge: TextStyle,
    val telemetryMedium: TextStyle,
    val telemetrySmall: TextStyle,
    val microStamp: TextStyle,
    val badge: TextStyle,
    val pageTitle: TextStyle,
    val sectionTitle: TextStyle,
    val rowTitle: TextStyle,
    val body: TextStyle,
    val caption: TextStyle,
    val ctaLabel: TextStyle,
)

val NikonsnapType = NikonsnapTypeTokens(
    displayHero = TextStyle(
        fontFamily = JuraFontFamily,
        fontWeight = FontWeight.Bold,
        fontSize = 32.sp,
        lineHeight = 38.sp,
        letterSpacing = 0.2.sp,
    ),
    wordmark = TextStyle(
        fontFamily = JuraFontFamily,
        fontWeight = FontWeight.Bold,
        fontSize = 21.sp,
        lineHeight = 25.sp,
        letterSpacing = 0.5.sp,
    ),
    telemetryHero = TextStyle(
        fontFamily = BarlowScFontFamily,
        fontWeight = FontWeight.Bold,
        fontSize = 50.sp,
        lineHeight = 54.sp,
        letterSpacing = (-0.5).sp,
        fontFeatureSettings = "tnum",
    ),
    telemetryLarge = TextStyle(
        fontFamily = BarlowScFontFamily,
        fontWeight = FontWeight.SemiBold,
        fontSize = 31.sp,
        lineHeight = 35.sp,
        letterSpacing = 0.sp,
        fontFeatureSettings = "tnum",
    ),
    telemetryMedium = TextStyle(
        fontFamily = BarlowScFontFamily,
        fontWeight = FontWeight.SemiBold,
        fontSize = 20.sp,
        lineHeight = 24.sp,
        fontFeatureSettings = "tnum",
    ),
    telemetrySmall = TextStyle(
        fontFamily = BarlowScFontFamily,
        fontWeight = FontWeight.Medium,
        fontSize = 14.sp,
        lineHeight = 18.sp,
        fontFeatureSettings = "tnum",
    ),
    microStamp = TextStyle(
        fontFamily = BarlowScFontFamily,
        fontWeight = FontWeight.SemiBold,
        fontSize = 11.sp,
        lineHeight = 14.sp,
        letterSpacing = 0.75.sp,
        fontFeatureSettings = "tnum",
    ),
    badge = TextStyle(
        fontFamily = BarlowScFontFamily,
        fontWeight = FontWeight.SemiBold,
        fontSize = 11.5.sp,
        lineHeight = 14.sp,
        letterSpacing = 0.35.sp,
        fontFeatureSettings = "tnum",
    ),
    pageTitle = TextStyle(
        fontFamily = JuraFontFamily,
        fontWeight = FontWeight.Bold,
        fontSize = 30.sp,
        lineHeight = 36.sp,
        letterSpacing = 0.1.sp,
    ),
    sectionTitle = TextStyle(
        fontFamily = JuraFontFamily,
        fontWeight = FontWeight.SemiBold,
        fontSize = 17.5.sp,
        lineHeight = 22.sp,
    ),
    rowTitle = TextStyle(
        fontFamily = BarlowScFontFamily,
        fontWeight = FontWeight.Medium,
        fontSize = 16.sp,
        lineHeight = 21.sp,
    ),
    body = TextStyle(
        fontFamily = BarlowScFontFamily,
        fontWeight = FontWeight.Normal,
        fontSize = 14.5.sp,
        lineHeight = 21.sp,
    ),
    caption = TextStyle(
        fontFamily = BarlowScFontFamily,
        fontWeight = FontWeight.Normal,
        fontSize = 12.5.sp,
        lineHeight = 18.sp,
    ),
    ctaLabel = TextStyle(
        fontFamily = BarlowScFontFamily,
        fontWeight = FontWeight.SemiBold,
        fontSize = 16.sp,
        lineHeight = 20.sp,
    ),
)

val MaterialTypography = Typography(
    headlineLarge = NikonsnapType.displayHero,
    headlineMedium = NikonsnapType.pageTitle,
    headlineSmall = NikonsnapType.pageTitle,
    titleLarge = NikonsnapType.sectionTitle,
    titleMedium = NikonsnapType.sectionTitle,
    titleSmall = NikonsnapType.rowTitle,
    bodyLarge = NikonsnapType.rowTitle,
    bodyMedium = NikonsnapType.body,
    bodySmall = NikonsnapType.caption,
    labelLarge = NikonsnapType.ctaLabel,
    labelMedium = NikonsnapType.caption,
    labelSmall = NikonsnapType.microStamp,
)

private val LATIN_FONT_SYMBOLS = setOf('·', '•', '×', '—', '–', '°', '±', '→', '←')

internal fun isLatinFontGlyph(ch: Char): Boolean =
    ch in '\u0021'..'\u007E' || ch in LATIN_FONT_SYMBOLS

/**
 * Splits [text] into `(segment, isLatinRun)` pairs so Latin/numerals/technical
 * symbols render cleanly in Jura (titles) or Barlow Semi Condensed (UI & stamps)
 * while CJK characters stay in SystemSans.
 */
internal fun splitMixedFontRuns(text: String): List<Pair<String, Boolean>> {
    if (text.isEmpty()) return emptyList()
    val result = ArrayList<Pair<String, Boolean>>()
    val sb = StringBuilder()
    var currentLatin: Boolean? = null

    for (i in text.indices) {
        val ch = text[i]
        val isLatin = if (ch == ' ') {
            val nextNonSpace = text.drop(i + 1).firstOrNull { it != ' ' }
            if (currentLatin == true && nextNonSpace != null && isLatinFontGlyph(nextNonSpace)) {
                true
            } else {
                currentLatin ?: false
            }
        } else {
            isLatinFontGlyph(ch)
        }

        if (currentLatin != null && currentLatin != isLatin && sb.isNotEmpty()) {
            result.add(sb.toString() to currentLatin)
            sb.clear()
        }
        currentLatin = isLatin
        sb.append(ch)
    }
    if (sb.isNotEmpty() && currentLatin != null) {
        result.add(sb.toString() to currentLatin)
    }
    return result
}

fun buildMixedAnnotatedString(
    text: String,
    cameraAccent: Boolean = false,
    preferTitleFont: Boolean = false,
): AnnotatedString {
    val runs = splitMixedFontRuns(text)
    val latinFamily = if (preferTitleFont) JuraFontFamily else BarlowScFontFamily
    return buildAnnotatedString {
        for ((segment, isLatin) in runs) {
            if (isLatin) {
                pushStyle(
                    SpanStyle(
                        fontFamily = latinFamily,
                        letterSpacing = if (cameraAccent) 0.35.sp else TextUnit.Unspecified,
                    )
                )
                append(segment)
                pop()
            } else {
                pushStyle(SpanStyle(fontFamily = SystemSansFontFamily))
                append(segment)
                pop()
            }
        }
    }
}

/**
 * Renders mixed CJK + Latin/digit text with intentional font pairing:
 * Jura for heading/title styles, Barlow Semi Condensed for telemetry/stamps/UI,
 * and SystemSans for CJK glyphs.
 */
@Composable
fun MixedText(
    text: String,
    modifier: Modifier = Modifier,
    color: Color = Color.Unspecified,
    style: TextStyle = LocalTextStyle.current,
    cameraAccent: Boolean = false,
    maxLines: Int = Int.MAX_VALUE,
    overflow: TextOverflow = TextOverflow.Clip,
    textAlign: TextAlign? = null,
) {
    val preferTitleFont = style.fontFamily == JuraFontFamily && !cameraAccent
    val annotated = remember(text, cameraAccent, preferTitleFont) {
        buildMixedAnnotatedString(text, cameraAccent = cameraAccent, preferTitleFont = preferTitleFont)
    }
    androidx.compose.material3.Text(
        text = annotated,
        modifier = modifier,
        color = color,
        style = style,
        maxLines = maxLines,
        overflow = overflow,
        textAlign = textAlign,
    )
}
