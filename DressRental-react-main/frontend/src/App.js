import React from 'react';
import {
  BrowserRouter as Router,
  Link as RouterLink,
  Routes,
  Route,
  useMatch
} from 'react-router-dom';
import {
  Flex,
  Box,
  List,
  ListItem,
  Menu,
  MenuButton,
  MenuList,
  MenuItem,
  MenuDivider,
  Container,
  HStack,
  Input,
  InputGroup,
  InputLeftElement,
  Image
} from '@chakra-ui/react';
import { FaSearch, FaUser } from 'react-icons/fa';

import { useGetMe } from 'actions/me';
import { useDeleteToken } from 'actions/token';
import { usePermissao } from 'customHooks';
import { useLocalStorage } from 'customHooks';
import { GlobalContext } from 'globalContext';

import Alugueis from 'pages/Alugueis';
import Anunciantes from 'pages/Anunciantes';
import Caixa from 'pages/Caixa';
import Clientes from 'pages/Clientes';
import Configuracoes from 'pages/Configuracoes';
import Inicio from 'pages/Inicio';
import Itens from 'pages/Itens';
import Lavanderias from 'pages/Lavanderias';
import Vendedoras from 'pages/Vendedoras';

import ModalLogin from './ModalLogin';

import PermissaoRoute from 'components/ui/PermissaoRoute';
import { useGetPermissoes } from 'actions/permissoes';

const NavbarButton = React.forwardRef(
  ({ leftIcon, children, ...rest }, ref) => (
    <Box
      ref={ref}
      as="button"
      display="flex"
      alignItems="center"
      cursor="pointer"
      px={4}
      color="text.secondary"
      fontSize="14px"
      fontWeight="600"
      _hover={{ color: 'brand.500', outline: 'none' }}
      _focus={{ outline: 'none' }}
      _focusVisible={{ boxShadow: 'focus' }}
      {...rest}
    >
      {leftIcon && <Box as={leftIcon} mr={1} />}
      {children}
    </Box>
  )
);

const NavbarLink = ({ to, children }) => {
  const isActive = useMatch({ path: to + "/*", exact: false });

  return (
    <NavbarButton
      as={RouterLink}
      to={to}
      height="100%"
      borderBottom="2px solid"
      borderColor={isActive ?'brand.400' : 'transparent'}
      data-active={isActive ?'true' : undefined}
      color={isActive ?'brand.500' : 'text.primary'}
      bg={isActive && 'brand.50'}
      _hover={!isActive && { color: 'brand.500' }}
    >
      {children}
    </NavbarButton>
  );
};


const AccountMenuItem = ({ me }) => {
  if (me && me.data.vendedora) {
    return (
      <MenuItem as={RouterLink} to={`/vendedoras/${me.data.vendedora}`}>
        Conta
      </MenuItem>
    );
  } else {
    return <MenuItem>Conta</MenuItem>;
  }
};

const MainNavbar = () => {
  const { data: me } = useGetMe();
  const logout = useDeleteToken();
  const { value: podeVerVendedora } = usePermissao(
    'vendedora.change_vendedora'
  );
  const { value: podeVerCaixa } = usePermissao('common.change_configuracoes');
  const { value: podeMudarConfiguracoes } = usePermissao(
    'common.change_configuracoes'
  );

  return (
    <Flex
      as="nav"
      height="41px"
      direction="row"
      align="center"
      bg="white"
      position="fixed"
      top={0}
      width="100%"
      borderBottom="1px solid"
      borderColor="gray.200"
      boxShadow="0 1px 12px rgba(17, 24, 39, 0.06)"
      zIndex="docked"
      px={4}
    >
      <Container
        direction="row"
        display="flex"
        align="center"
        height="41px"
        maxWidth="1440px"
        px={{ base: 3, md: 6, xl: 8 }}
      >
        <HStack spacing={0}>
          <Flex pr={4}
            as={RouterLink}
            to="/"
            height="100%"
            align="center"
            color="brand.400"
            fontSize="lg"
            fontWeight="800"
            whiteSpace={"nowrap"}
          >
            <Image src="/logo.svg" alt="DressRental" h="28px" fallback={<Box>DressRental</Box>} />
          </Flex>
          <List height="100%" display={{ base: "none", md: "flex" }} >

            <ListItem>
              <NavbarLink to="/anunciantes">Anunciantes</NavbarLink>
            </ListItem>
            <ListItem>
              <NavbarLink to="/clientes">Clientes</NavbarLink>
            </ListItem>
            {podeVerVendedora && (
              <ListItem>
                <NavbarLink to="/vendedoras">Vendedoras</NavbarLink>
              </ListItem>
            )}
            <ListItem>
              <NavbarLink to="/itens">Itens</NavbarLink>
            </ListItem>
            <ListItem>
              <NavbarLink to="/aluguel">Aluguéis</NavbarLink>
            </ListItem>
            <ListItem>
              <NavbarLink to="/lavanderia">Lavanderia</NavbarLink>
            </ListItem>

          </List>
        </HStack>
        <InputGroup
          size="sm"
          maxW="320px"
          ml="auto"
          display={{ base: 'none', lg: 'flex' }}
        >
          <InputLeftElement pointerEvents="none" color="text.secondary">
            <FaSearch />
          </InputLeftElement>
          <Input rounded="full" placeholder="Buscar..." />
        </InputGroup>
        <Menu>
          {({ isOpen }) => (
            <>
              <MenuButton
                as={NavbarButton}
                leftIcon={FaUser}
                ml={{ base: 'auto', lg: 4 }}
                {...(isOpen && { color: 'brand.500' })}
              >
                {me && me.data.nome}
              </MenuButton>
              <MenuList>
                <MenuItem as={RouterLink} to="/anunciantes" display={{ base: "flex", md: "none" }}>
                  Anunciantes
                </MenuItem>
                <MenuItem as={RouterLink} to="/clientes" display={{ base: "flex", md: "none" }}>
                  Clientes
                </MenuItem>
                {podeVerVendedora && (
                  <MenuItem as={RouterLink} to="/vendedoras" display={{ base: "flex", md: "none" }}>
                    Vendedoras
                  </MenuItem>
                )}
                <MenuItem as={RouterLink} to="/itens" display={{ base: "flex", md: "none" }}>
                  Itens
                </MenuItem>
                <MenuItem as={RouterLink} to="/aluguel" display={{ base: "flex", md: "none" }}>
                  Aluguéis
                </MenuItem>
                <MenuItem as={RouterLink} to="/lavanderia" display={{ base: "flex", md: "none" }}>
                  Lavanderia
                </MenuItem>


                {me && me.data.vendedora && <AccountMenuItem me={me} />}
                {podeVerCaixa && (
                  <MenuItem as={RouterLink} to="/caixa">
                    Caixa
                  </MenuItem>
                )}
                {podeMudarConfiguracoes && (
                  <MenuItem as={RouterLink} to="/configuracoes">
                    Configurações
                  </MenuItem>
                )}
                <MenuDivider />
                <MenuItem onClick={logout}>Sair</MenuItem>
              </MenuList>
            </>
          )}
        </Menu>
      </Container>
    </Flex>
  );
};

const AppLogged = () => {
  const { status } = useGetMe();
  const { status:statusp } = useGetPermissoes();
  if (status === 'loading' || statusp == 'loading') return <Box>Carregando...</Box>;
  return (
    <Router>
      <MainNavbar />
      <Box as="main" mt="41px" minH="calc(100vh - 41px)" w="100%">
        <Container maxWidth="1440px" px={{ base: 3, md: 6, xl: 8 }}>
          <Routes>
            <Route path="/anunciantes/*" element={<Anunciantes />} />
            <Route path="/clientes/*" element={<Clientes />} />
            <Route path="/vendedoras/*" element={<PermissaoRoute permissao="vendedora.change_vendedora"><Vendedoras /></PermissaoRoute>} />
            <Route path="/itens/*" element={<Itens />} />
            <Route path="/aluguel/*" element={<Alugueis />} />
            <Route path="/lavanderia/*" element={<Lavanderias />} />
            <Route path="/caixa/*" element={<PermissaoRoute permissao="common.change_configuracoes"><Caixa /></PermissaoRoute>} />
            <Route path="/configuracoes/*" element={<PermissaoRoute permissao="common.change_configuracoes"><Configuracoes /></PermissaoRoute>} />
            <Route index element={<Inicio />} />
          </Routes>
        </Container>
      </Box>
    </Router>
  );
};

const App = () => {
  const [token, setToken] = useLocalStorage('DressRental:token');

  return (
    <GlobalContext.Provider value={{ setToken }}>
      {token ?<AppLogged /> : <ModalLogin />}
    </GlobalContext.Provider>
  );
};

export default App;
