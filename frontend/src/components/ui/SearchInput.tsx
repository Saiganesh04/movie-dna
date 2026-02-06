import { forwardRef, InputHTMLAttributes } from 'react'
import { clsx } from 'clsx'
import { Search, X } from 'lucide-react'

interface SearchInputProps extends InputHTMLAttributes<HTMLInputElement> {
  onClear?: () => void
  isLoading?: boolean
}

const SearchInput = forwardRef<HTMLInputElement, SearchInputProps>(
  ({ className, onClear, isLoading, value, ...props }, ref) => {
    return (
      <div className={clsx('relative', className)}>
        <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-text-muted" />

        <input
          ref={ref}
          type="text"
          value={value}
          className="w-full pl-10 pr-10 py-3 bg-surface-light border border-border rounded-card text-text-primary placeholder-text-muted focus:outline-none focus:border-primary focus:ring-1 focus:ring-primary transition-colors"
          {...props}
        />

        {isLoading ? (
          <div className="absolute right-3 top-1/2 -translate-y-1/2">
            <div className="w-5 h-5 border-2 border-surface-light border-t-primary rounded-full animate-spin" />
          </div>
        ) : value ? (
          <button
            type="button"
            onClick={onClear}
            className="absolute right-3 top-1/2 -translate-y-1/2 p-1 text-text-muted hover:text-text-primary transition-colors"
            aria-label="Clear search"
          >
            <X className="w-4 h-4" />
          </button>
        ) : null}
      </div>
    )
  }
)

SearchInput.displayName = 'SearchInput'

export default SearchInput
