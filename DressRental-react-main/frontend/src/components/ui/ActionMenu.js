import React from 'react';
import { IconButton, Menu, MenuButton, MenuItem, MenuList } from '@chakra-ui/react';
import { FaEllipsisV } from 'react-icons/fa';

const ActionMenu = ({ actions = [], label = 'Mais ações' }) => (
  <Menu>
    <MenuButton
      as={IconButton}
      aria-label={label}
      icon={<FaEllipsisV />}
      size="sm"
      variant="ghost"
      onClick={event => event.stopPropagation()}
    />
    <MenuList>
      {actions.map(action => (
        <MenuItem
          key={action.label}
          icon={action.icon}
          color={action.color}
          onClick={event => {
            event.stopPropagation();
            action.onClick();
          }}
        >
          {action.label}
        </MenuItem>
      ))}
    </MenuList>
  </Menu>
);

export default ActionMenu;
