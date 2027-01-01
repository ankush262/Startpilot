// From Uiverse.io by adamgiebl - https://uiverse.io/adamgiebl/ordinary-impala-4
// MIT License, Copyright (c) adamgiebl (Adam Giebl)
//
// TextInput — the Uiverse soft-shadow input as a reusable StartPilot
// component. Used for search boxes (Team, Startup Pulse, Library) and
// Sana's Topic/Audience fields in Marketing. Form fields that belong to
// the Warm Editorial form system (auth, idea entry, research brief) keep
// the existing .input style. Styles live in src/styles/text-input.css,
// scoped under .sp-input-wrapper/.sp-input because the original
// .input-wrapper/.input names collide with StartPilot's own .input class.
// fullWidth stretches the input to its container (default is the
// original 13em); every other prop passes through to the <input>.
export default function TextInput({
  fullWidth = false,
  wrapperClassName = '',
  className = '',
  type = 'text',
  name = 'text',
  placeholder = 'Type here...',
  ...props
}) {
  return (
    <div className={`sp-input-wrapper${fullWidth ? ' sp-input-wrapper--full' : ''}${wrapperClassName ? ` ${wrapperClassName}` : ''}`}>
      <input
        type={type}
        name={name}
        placeholder={placeholder}
        className={`sp-input${className ? ` ${className}` : ''}`}
        {...props}
      />
    </div>
  )
}
