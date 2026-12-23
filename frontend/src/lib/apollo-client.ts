import {
  ApolloClient,
  HttpLink,
  InMemoryCache,
} from "@apollo/client";

const endpoint = process.env.NEXT_PUBLIC_APPSYNC_URL;
const apiKey = process.env.NEXT_PUBLIC_APPSYNC_API_KEY;

const httpLink = new HttpLink({
  uri: endpoint || "http://localhost:4000/graphql",
  headers: apiKey
    ? {
        "x-api-key": apiKey,
      }
    : {},
});

export const apolloClient = new ApolloClient({
  link: httpLink,
  cache: new InMemoryCache(),
});
