import { extendTheme } from '@chakra-ui/react';

const focusRing = '0 0 0 3px rgba(233, 95, 106, 0.18)';

const theme = extendTheme({
  colors: {
    brand: {
      50: '#FCE8EA',
      100: '#F9D2D6',
      200: '#F3AAB1',
      300: '#EE828B',
      400: '#E95F6A',
      500: '#D94E5A',
      600: '#B83F49',
      700: '#94323A',
      800: '#72262D',
      900: '#4E1A1F'
    },
    surface: {
      page: '#FAFAFA',
      card: '#FFFFFF',
      muted: '#F9FAFB'
    },
    text: {
      primary: '#111827',
      secondary: '#6B7280',
      muted: '#9CA3AF'
    },
    semantic: {
      success: '#22C55E',
      warning: '#F59E0B',
      error: '#EF4444',
      info: '#3B82F6',
      purple: '#8B5CF6'
    }
  },
  fonts: {
    heading: 'Inter, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif',
    body: 'Inter, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif'
  },
  radii: {
    sm: '6px',
    md: '8px',
    lg: '12px',
    xl: '16px'
  },
  shadows: {
    card: '0 12px 32px rgba(17, 24, 39, 0.06)',
    soft: '0 8px 24px rgba(17, 24, 39, 0.08)',
    focus: focusRing
  },
  styles: {
    global: {
      body: {
        bg: 'surface.page',
        color: 'text.primary',
        fontSize: '14px'
      },
      '#root': {
        minH: '100vh'
      },
      '::selection': {
        bg: 'brand.100'
      }
    }
  },
  components: {
    Alert: {
      baseStyle: {
        container: {
          borderRadius: 'md'
        }
      }
    },
    Badge: {
      baseStyle: {
        borderRadius: 'full',
        px: 2,
        py: 0.5,
        textTransform: 'none',
        fontWeight: '600'
      }
    },
    Button: {
      baseStyle: {
        borderRadius: 'md',
        fontWeight: '600',
        _focusVisible: {
          boxShadow: 'focus'
        }
      },
      variants: {
        solid: props => ({
          ...(props.colorScheme === 'blue' && {
            bg: 'brand.400',
            color: 'white',
            boxShadow: 'soft',
            _hover: {
              bg: 'brand.500',
              _disabled: {
                bg: 'brand.400'
              }
            },
            _active: {
              bg: 'brand.600'
            }
          })
        }),
        outline: props => ({
          ...(props.colorScheme === 'blue' && {
            borderColor: 'brand.200',
            color: 'brand.500',
            _hover: {
              bg: 'brand.50'
            }
          })
        })
      }
    },
    FormLabel: {
      baseStyle: {
        color: 'text.secondary',
        fontSize: 'xs',
        fontWeight: '700',
        mb: 1.5
      }
    },
    Input: {
      baseStyle: {
        field: {
          borderColor: 'gray.200',
          borderRadius: 'md',
          color: 'text.primary',
          _placeholder: {
            color: 'text.muted'
          },
          _focusVisible: {
            borderColor: 'brand.400',
            boxShadow: focusRing
          },
          _invalid: {
            borderColor: 'semantic.error',
            boxShadow: '0 0 0 1px #EF4444'
          }
        }
      }
    },
    Menu: {
      baseStyle: {
        list: {
          borderColor: 'gray.200',
          borderRadius: 'lg',
          boxShadow: 'soft',
          py: 2
        },
        item: {
          fontSize: 'sm',
          _focus: {
            bg: 'brand.50',
            color: 'brand.600'
          }
        }
      }
    },
    Modal: {
      baseStyle: {
        dialog: {
          borderRadius: 'xl',
          boxShadow: 'card'
        }
      }
    },
    Popover: {
      baseStyle: {
        content: {
          borderColor: 'gray.200',
          borderRadius: 'lg',
          boxShadow: 'soft'
        },
        popper: {
          maxWidth: 'unset',
          width: 'unset'
        }
      }
    },
    Radio: {
      baseStyle: {
        control: {
          _checked: {
            bg: 'brand.400',
            borderColor: 'brand.400',
            _hover: {
              bg: 'brand.500',
              borderColor: 'brand.500'
            }
          },
          _focusVisible: {
            boxShadow: focusRing
          }
        }
      }
    },
    Select: {
      baseStyle: {
        field: {
          borderColor: 'gray.200',
          borderRadius: 'md',
          _focusVisible: {
            borderColor: 'brand.400',
            boxShadow: focusRing
          }
        }
      }
    },
    Table: {
      baseStyle: {
        th: {
          color: 'text.secondary',
          fontSize: 'xs',
          fontWeight: '700',
          textTransform: 'none',
          letterSpacing: 'normal',
          borderColor: 'gray.200'
        },
        td: {
          borderColor: 'gray.200'
        }
      }
    },
    Tag: {
      baseStyle: {
        container: {
          borderRadius: 'full',
          fontWeight: '600'
        }
      }
    },
    Textarea: {
      baseStyle: {
        borderColor: 'gray.200',
        borderRadius: 'md',
        _placeholder: {
          color: 'text.muted'
        },
        _focusVisible: {
          borderColor: 'brand.400',
          boxShadow: focusRing
        },
        _invalid: {
          borderColor: 'semantic.error',
          boxShadow: '0 0 0 1px #EF4444'
        }
      }
    }
  }
});

export default theme;
