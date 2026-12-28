// What iOS draws outside the app, always the same few views, filled with the app's cards. Apple draws widgets from SwiftUI only. This program is not the app:
// it is begun by iOS now and then, reads the cards and ends.
import ActivityKit
import SwiftUI
import WidgetKit

// ---------------------------------------------------------------- the views

private extension Color {
    /// 0 is none, and then `or` is taken.
    init(_ argb: UInt32, or: Color) {
        // One after the other: in one expression this is much for the compiler, which gives up when it takes too long.
        func part(_ shift: UInt32) -> Double { Double((argb >> shift) & 255) / 255 }
        let own = Color(.sRGB, red: part(16), green: part(8), blue: part(0), opacity: part(24))
        self = argb == 0 ? or : own
    }
}

private extension Card {
    var inkColor: Color { Color(ink, or: .primary) }
    var softColor: Color { Color(soft, or: .secondary) }
    var tintColor: Color { Color(tint, or: .accentColor) }
    var paperColor: Color { Color(paper, or: Color(uiColor: .systemBackground)) }
}

private struct Picture: View {
    let card: Card
    let size: CGFloat
    var body: some View {
        if let image = Shelf.picture(card.picture) { Image(uiImage: image).resizable().scaledToFit().frame(width: size, height: size).accessibilityHidden(true) }
    }
}

/// Counts by itself.
private struct Until: View {
    let card: Card
    let now: Date
    var body: some View {
        if let ends = card.ends(at: now) { Text(timerInterval: now...ends, countsDown: true).monospacedDigit() }
    }
}

private struct Bar: View {
    let card: Card
    let now: Date
    var body: some View {
        if card.progress >= 0 {
            ProgressView(value: min(card.progress, 1)).tint(card.tintColor)
        } else if card.since > 0, card.since < card.until, card.ends(at: now) != nil {
            ProgressView(timerInterval: Date(timeIntervalSince1970: card.since)...Date(timeIntervalSince1970: card.until), countsDown: false, label: { EmptyView() }, currentValueLabel: { EmptyView() })
                .tint(card.tintColor)
        }
    }
}

private struct Words: View {
    let card: Card
    let large: CGFloat
    var body: some View {
        VStack(alignment: .leading, spacing: 2) {
            if !card.title.isEmpty { Text(card.title).font(.system(size: large, weight: .semibold)).foregroundStyle(card.inkColor).lineLimit(1) }
            if !card.line.isEmpty { Text(card.line).font(.system(size: large * 0.8)).foregroundStyle(card.softColor).lineLimit(2) }
        }
    }
}

/// On the home screen.
private struct Square: View {
    let card: Card
    let now: Date
    let wide: Bool
    var body: some View {
        VStack(alignment: .leading, spacing: 6) {
            if wide {
                HStack(spacing: 12) { Picture(card: card, size: 52); Words(card: card, large: 17); Spacer(minLength: 0) }
            } else {
                Picture(card: card, size: 40)
                Words(card: card, large: 15)
            }
            Spacer(minLength: 0)
            if !card.number.isEmpty { Text(card.number).font(.system(size: 30, weight: .bold, design: .rounded)).foregroundStyle(card.inkColor).lineLimit(1).minimumScaleFactor(0.5) }
            Until(card: card, now: now).font(.system(size: 26, weight: .semibold, design: .rounded)).foregroundStyle(card.inkColor)
            Bar(card: card, now: now)
        }
        .frame(maxWidth: .infinity, maxHeight: .infinity, alignment: .topLeading)
    }
}

/// The round one on the lock screen.
private struct Round: View {
    let card: Card
    let now: Date
    var body: some View {
        ZStack {
            AccessoryWidgetBackground()
            if card.progress >= 0 {
                Gauge(value: min(card.progress, 1)) { EmptyView() } currentValueLabel: { Text(card.number.isEmpty ? String(card.title.prefix(3)) : card.number) }.gaugeStyle(.accessoryCircularCapacity)
            } else if card.ends(at: now) != nil {
                Until(card: card, now: now).multilineTextAlignment(.center).font(.system(size: 14, weight: .semibold)).minimumScaleFactor(0.6).padding(3)
            } else {
                Text(card.number.isEmpty ? card.title : card.number).font(.system(size: 16, weight: .semibold)).minimumScaleFactor(0.4).lineLimit(2).multilineTextAlignment(.center).padding(4)
            }
        }
    }
}

private struct Flat: View {
    let card: Card
    let now: Date
    var body: some View {
        VStack(alignment: .leading, spacing: 1) {
            if !card.title.isEmpty { Text(card.title).font(.headline).lineLimit(1).widgetAccentable() }
            if card.ends(at: now) != nil { Until(card: card, now: now) } else if !card.number.isEmpty { Text(card.number).lineLimit(1) }
            if !card.line.isEmpty { Text(card.line).font(.caption).lineLimit(1) }
            Bar(card: card, now: now)
        }
        .frame(maxWidth: .infinity, alignment: .leading)
    }
}

private struct Face: View {
    let entry: Moment
    @Environment(\.widgetFamily) private var family
    var body: some View {
        content.widgetURL(entry.card.url).containerBackground(for: .widget) { entry.card.paperColor }
    }

    @ViewBuilder private var content: some View {
        switch family {
        case .accessoryCircular: Round(card: entry.card, now: entry.date)
        case .accessoryRectangular: Flat(card: entry.card, now: entry.date)
        // One line, in which iOS takes texts only.
        case .accessoryInline: Text([entry.card.title, entry.card.number].filter { !$0.isEmpty }.joined(separator: "  "))
        default: Square(card: entry.card, now: entry.date, wide: family != .systemSmall)
        }
    }
}

// ---------------------------------------------------------------- when they are drawn

private struct Moment: TimelineEntry {
    let date: Date
    let card: Card
}

private struct Plan: TimelineProvider {
    let id: String
    /// What stands there before the app has shown anything.
    let name: String

    private func now() -> Moment { moments().first ?? Moment(date: .now, card: Card(title: name)) }

    /// Now, then each card at its time, and one more moment for the end of a countdown.
    private func moments() -> [Moment] {
        let now = Date.now
        let cards = Shelf.read(id).enumerated().sorted { ($0.element.from, $0.offset) < ($1.element.from, $1.offset) }.map(\.element)
        guard let first = cards.last(where: { $0.from <= now.timeIntervalSince1970 }) ?? cards.first else { return [] }
        let steps = [Moment(date: now, card: first)] + cards.filter { $0.from > now.timeIntervalSince1970 && $0 != first }.map { Moment(date: Date(timeIntervalSince1970: $0.from), card: $0) }
        var out: [Moment] = []
        for (i, step) in steps.enumerated() {
            out.append(step)
            if let ends = step.card.ends(at: step.date), i + 1 == steps.count || ends < steps[i + 1].date { out.append(Moment(date: ends, card: step.card)) }
        }
        return out
    }

    func placeholder(in context: Context) -> Moment { Moment(date: .now, card: Card(title: name)) }
    func getSnapshot(in context: Context, completion: @escaping (Moment) -> Void) { completion(now()) }
    // `.never`: the app says when there is something new.
    func getTimeline(in context: Context, completion: @escaping (Timeline<Moment>) -> Void) {
        let all = moments()
        completion(Timeline(entries: all.isEmpty ? [now()] : all, policy: .never))
    }
}

private func families(_ words: String) -> [WidgetFamily] {
    let all: [String: WidgetFamily] = ["small": .systemSmall, "medium": .systemMedium, "large": .systemLarge, "circle": .accessoryCircular, "bar": .accessoryRectangular, "line": .accessoryInline]
    return words.split(separator: " ").compactMap { all[String($0)] }
}

// ---------------------------------------------------------------- the Live Activity

private struct LockScreen: View {
    let card: Card
    var body: some View {
        VStack(alignment: .leading, spacing: 8) {
            HStack(spacing: 12) {
                Picture(card: card, size: 44)
                Words(card: card, large: 17)
                Spacer(minLength: 8)
                Side(card: card).font(.system(size: 26, weight: .semibold, design: .rounded)).foregroundStyle(card.inkColor)
            }
            Bar(card: card, now: .now)
        }
        .padding(16)
    }
}

/// What is short enough for a side: the countdown, or the number.
private struct Side: View {
    let card: Card
    var wide: CGFloat = 110
    var body: some View {
        if card.ends(at: .now) != nil {
            // Without a width it would take all there is.
            Until(card: card, now: .now).multilineTextAlignment(.trailing).frame(maxWidth: wide, alignment: .trailing)
        } else if !card.number.isEmpty { Text(card.number).lineLimit(1) }
    }
}

private struct Mark: View {
    let card: Card
    let size: CGFloat
    var body: some View {
        if card.picture.isEmpty { Circle().fill(card.tintColor).frame(width: size * 0.5, height: size * 0.5) } else { Picture(card: card, size: size) }
    }
}

struct LiveCard: Widget {
    var body: some WidgetConfiguration {
        ActivityConfiguration(for: BoneLive.self) { context in
            let card = context.state.card
            LockScreen(card: card).widgetURL(card.url).activityBackgroundTint(card.paper == 0 ? nil : card.paperColor)
        } dynamicIsland: { context in
            let card = context.state.card
            // The island is black, whatever the card is.
            let ink = card.paper == 0 && card.ink != 0 ? card.inkColor : Color.white
            return DynamicIsland {
                DynamicIslandExpandedRegion(.leading) { Mark(card: card, size: 40).padding(.leading, 4) }
                DynamicIslandExpandedRegion(.trailing) { Side(card: card).font(.system(size: 22, weight: .semibold, design: .rounded)).foregroundStyle(ink).padding(.trailing, 4) }
                DynamicIslandExpandedRegion(.bottom) {
                    VStack(alignment: .leading, spacing: 4) {
                        if !card.title.isEmpty { Text(card.title).font(.system(size: 17, weight: .semibold)).foregroundStyle(ink).lineLimit(1) }
                        if !card.line.isEmpty { Text(card.line).font(.system(size: 14)).foregroundStyle(ink.opacity(0.7)).lineLimit(1) }
                        Bar(card: card, now: .now)
                    }
                    .frame(maxWidth: .infinity, alignment: .leading).padding(.horizontal, 6)
                }
            } compactLeading: {
                Mark(card: card, size: 24)
            } compactTrailing: {
                Side(card: card, wide: 52).font(.system(size: 14, weight: .semibold)).foregroundStyle(ink)
            } minimal: {
                Mark(card: card, size: 22)
            }
            .widgetURL(card.url)
            .keylineTint(card.tint == 0 ? nil : card.tintColor)
        }
    }
}

// ---------------------------------------------------------------- the list, from the app's widgets.json

// each of widgets.json
struct Kind__N__: Widget {
    var body: some WidgetConfiguration {
        StaticConfiguration(kind: "__id__", provider: Plan(id: "__id__", name: "__name__")) { Face(entry: $0) }
            .configurationDisplayName(Text(verbatim: "__name__")).description(Text(verbatim: "__about__")).supportedFamilies(families("__sizes__"))
    }
}

// end of each
@main struct BoneWidgets: WidgetBundle {
    var body: some Widget {
        // each of widgets.json
        Kind__N__()
        // end of each
        LiveCard()
    }
}
