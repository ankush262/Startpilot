// MarketBars — TAM / SAM / SOM as nested relative bars inside the market
// card. Widths show the funnel shape only (relative scale, labelled);
// real money sizing must come from cited inputs in the text below.
export default function MarketBars({ customer, location }) {
  return (
    <div className="market-bars" aria-label="Market funnel, relative scale">
      <div className="market-bar">
        <b>TAM</b>
        <div className="market-track"><div className="market-fill tam">All {customer} · India</div></div>
      </div>
      <div className="market-bar">
        <b>SAM</b>
        <div className="market-track"><div className="market-fill sam">Reachable · {location}</div></div>
      </div>
      <div className="market-bar">
        <b>SOM</b>
        <div className="market-track"><div className="market-fill som">Paying · Year 1</div></div>
      </div>
      <p className="muted small" style={{ margin: 0 }}>
        Funnel shape only — relative scale, not money. Size each layer bottom-up with cited inputs.
      </p>
    </div>
  )
}
